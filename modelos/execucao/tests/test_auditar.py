"""Auditoria antes do go-live (framework, seção 15.3): cada item reprova quando quebra, e sem auditoria não se publica.

Roda os comandos de verdade, num projeto de teste com uma suíte mínima. Só o pip e o pip-audit são simulados, porque
dependem da máquina e da internet.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from scripts import auditar

RAIZ = Path(__file__).resolve().parents[1]
PLANO = "docs/plano-ativo.json"
FORA = shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache", "tests", "framework", ".venv", ".git", "clientes")


def git(raiz: Path, *args: str) -> str:
    env = {k: v for k, v in shutil.os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=raiz, env=env,
                          capture_output=True, text=True, check=True).stdout.strip()


def escrever(raiz: Path, arquivo: str, texto: str) -> None:
    (raiz / arquivo).parent.mkdir(parents=True, exist_ok=True)
    (raiz / arquivo).write_text(texto, encoding="utf-8")


def plano(raiz: Path, no_passo: dict | None = None, **no_plano) -> None:
    p = json.loads((raiz / PLANO).read_text(encoding="utf-8"))
    p.update(no_plano)
    next(x for x in p["passos"] if x["id"] == p["passo_ativo"]).update(no_passo or {})
    escrever(raiz, PLANO, json.dumps(p, ensure_ascii=False))


def commitar(raiz: Path) -> str:
    git(raiz, "add", "-A")
    git(raiz, "commit", "-q", "--allow-empty", "-m", "x")
    return git(raiz, "rev-parse", "HEAD")


@pytest.fixture()
def projeto(tmp_path: Path, monkeypatch) -> Path:
    raiz = tmp_path / "projeto"
    shutil.copytree(RAIZ, raiz, ignore=FORA)
    escrever(raiz, "tests/test_ok.py", "def test_ok():\n    assert True\n")
    escrever(raiz, "tests/casos/.gitkeep", "")
    git(raiz, "init", "-q")
    commitar(raiz)
    linhas = (raiz / "requirements.txt").read_text(encoding="utf-8").splitlines()
    pedidas = dict(m.groups() for x in linhas if (m := auditar.FIXA.match(x)))
    monkeypatch.setattr(auditar, "versao_instalada", pedidas.get)
    de_verdade = auditar.rodar
    monkeypatch.setattr(auditar, "rodar", lambda r, *c: (True, "simulado") if {"pip", "pip_audit"} & set(c) else de_verdade(r, *c))
    return raiz


def vermelhos(raiz: Path) -> list[str]:
    return [i.nome for i in auditar.auditar(raiz) if not i.ok]


def test_projeto_em_ordem_e_aprovado_e_grava_o_registro(projeto):
    assert auditar.main(["--raiz", str(projeto)]) == 0
    (registro,) = (projeto / "docs/auditorias").glob("*.json")
    r = json.loads(registro.read_text(encoding="utf-8"))
    assert r["commit"] == git(projeto, "rev-parse", "HEAD") and all(i["ok"] for i in r["itens"])
    assert [i["nome"] for i in r["itens"]] == list(auditar.ITENS)


REPLAY = {"base": "tests/casos/replay/x.jsonl", "nucleo": "app.nucleo:nucleo"}
QUEBRAS = {
    "bibliotecas": lambda r: escrever(r, "requirements.txt", "pytest==0.0.1\n"),
    "testes": lambda r: escrever(r, "tests/test_ok.py", "def test_ok():\n    assert 1 == 2\n"),
    "código limpo": lambda r: escrever(r, "app/novo.py", "import os\n"),
    "segurança do código": lambda r: escrever(r, "app/novo.py", "import subprocess\n\nsubprocess.call(input(), shell=True)\n"),
    "plano e instruções": lambda r: plano(r, plano="docs/plans/nao-existe.md"),
    "passo ativo": lambda r: plano(r, {"autorizacao": {"texto": "ok"}}),
    "árvore do projeto": lambda r: escrever(r, "rascunho/a.md", "x"),
    "alcance da base": lambda r: escrever(r, "clientes/loja/campo-prompt.txt", "### SOBRE A EMPRESA\n## Horário\nDas 8h às 18h.\n"),
}


@pytest.mark.parametrize("item", QUEBRAS)
def test_cada_item_quebrado_reprova_so_ele_e_nada_e_gravado(projeto, item, capsys):
    QUEBRAS[item](projeto)
    commitar(projeto)
    assert auditar.main(["--raiz", str(projeto)]) == 1
    assert [x.split("  ")[1].split(":")[0] for x in capsys.readouterr().out.splitlines() if x.startswith("VERMELHO")] == [item]
    assert not list((projeto / "docs/auditorias").glob("*.json"))


@pytest.mark.parametrize("item, modulo", [("compatibilidade", "pip"), ("vulnerabilidades", "pip_audit")])
def test_pip_vermelho_reprova(projeto, monkeypatch, item, modulo):
    simulado = auditar.rodar
    monkeypatch.setattr(auditar, "rodar", lambda r, *c: (False, "achou") if modulo in c else simulado(r, *c))
    assert vermelhos(projeto) == [item]


def test_mudanca_sem_commit_reprova(projeto):
    escrever(projeto, "app/novo.py", "VALOR = 1\n")
    assert vermelhos(projeto) == ["tudo no commit"]


def test_replay_ausente_do_plano_reprova_e_rodada_vermelha_tambem(projeto):
    p = json.loads((projeto / PLANO).read_text(encoding="utf-8"))
    del p["replay"]
    escrever(projeto, PLANO, json.dumps(p))
    commitar(projeto)
    assert vermelhos(projeto) == ["replay"]
    escrever(projeto, "app/nucleo.py", "def nucleo(estado, turno):\n    return estado, {'movimento': 'answer'}\n")
    linha = {"conversa": "c1", "mensagem": "oi", "traducao": [], "movimento": "answer"}
    escrever(projeto, REPLAY["base"], json.dumps(linha))
    plano(projeto, replay=REPLAY)
    commitar(projeto)
    assert vermelhos(projeto) == []
    escrever(projeto, REPLAY["base"], json.dumps({**linha, "movimento": "transfer"}))
    commitar(projeto)
    assert vermelhos(projeto) == ["replay"]


# ---- go-live: só com o passo autorizado e a auditoria do commit que vai subir

@pytest.fixture()
def auditado(projeto) -> Path:
    commit = git(projeto, "rev-parse", "HEAD")
    auditar.gravar(projeto, [auditar.Item(n, True, "ok") for n in auditar.ITENS], commit)
    plano(projeto, {"estado": "autorizado"})
    commitar(projeto)
    return projeto


def problemas(raiz: Path) -> str:
    return " | ".join(auditar.conferir(raiz))


def test_go_live_com_auditoria_e_passo_autorizado_passa(auditado):
    assert problemas(auditado) == ""                       # depois dela só mudaram o registro e o estado no plano


def test_go_live_sem_auditoria_e_recusado(projeto):
    plano(projeto, {"estado": "autorizado"})
    commitar(projeto)
    assert "nenhuma auditoria aprovada" in problemas(projeto)


def test_go_live_com_passo_so_validado_e_recusado(auditado):
    plano(auditado, {"estado": "validado"})
    assert "autorizado" in problemas(auditado)


def test_codigo_mudado_depois_da_auditoria_e_recusado(auditado):
    escrever(auditado, "app/novo.py", "VALOR = 1\n")
    assert "fora do commit" in problemas(auditado)
    commitar(auditado)
    assert "nenhuma auditoria aprovada" in problemas(auditado)


@pytest.mark.parametrize("mudar", [lambda r: r["itens"].pop(), lambda r: r["itens"][0].update(ok=False)], ids=["falta item", "item vermelho"])
def test_registro_incompleto_ou_vermelho_nao_vale(auditado, mudar):
    (arquivo,) = (auditado / "docs/auditorias").glob("*.json")
    registro = json.loads(arquivo.read_text(encoding="utf-8"))
    mudar(registro)
    arquivo.write_text(json.dumps(registro), encoding="utf-8")
    assert "nenhuma auditoria aprovada" in problemas(auditado)


def test_agente_nao_publica_sem_auditoria(auditado):
    def publicar() -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(auditado / ".claude/hooks/trava.py"), "comando"], capture_output=True, text=True, check=False,
                              cwd=auditado, env={**shutil.os.environ, "CLAUDE_PROJECT_DIR": str(auditado)},
                              input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "docker compose up -d --build"}}))
    assert publicar().returncode == 0
    escrever(auditado, "app/novo.py", "VALOR = 1\n")
    commitar(auditado)
    r = publicar()
    assert r.returncode == 2 and "auditoria" in r.stderr
