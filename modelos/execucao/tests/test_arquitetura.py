"""T4, testes de arquitetura do projeto (framework, seções 15.3 e 15.7).

Rodar: python -m pytest -q tests/test_arquitetura.py
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
PASTAS = ["app", "scripts"]
DEPURACAO = re.compile(r"^\s*(breakpoint\(\)|import pdb|import ipdb|pdb\.set_trace\(\)|debugpy\.(listen|wait_for_client))",
                       re.MULTILINE)


def test_nenhum_ponto_de_parada_esquecido_no_codigo():
    achados = []
    for pasta in PASTAS:
        for arquivo in (RAIZ / pasta).rglob("*.py") if (RAIZ / pasta).is_dir() else []:
            texto = arquivo.read_text(encoding="utf-8")
            for m in DEPURACAO.finditer(texto):
                linha = texto.count("\n", 0, m.start()) + 1
                achados.append(f"{arquivo.relative_to(RAIZ)}:{linha}: {m.group(1)}")
    assert not achados, "Ponto de parada esquecido (tire antes do commit):\n" + "\n".join(achados)


ESTRUTURA = ["AGENTS.md", "CLAUDE.md", "docs/plans/README.md", "docs/plans/handoff.md", "docs/decisoes/README.md",
             "docs/architecture/decisions/README.md", "config/faixas.yaml", ".claude/rules/maquina.md",
             "docs/historico.md", "docs/pendencias.md", ".claude/settings.json", ".claude/hooks/trava.py", "docs/plano-ativo.json",
             "requirements.txt", ".gitignore", ".githooks/pre-commit", ".githooks/commit-msg",
             ".github/workflows/travas.yml", ".vscode/settings.json", ".vscode/launch.json",
             ".vscode/extensions.json", "scripts/conferir_arvore.py", "scripts/trazer_framework.py",
             "scripts/auditar.py", "docs/auditorias/CRITERIOS.md"]


def test_estrutura_padrao_do_repositorio():
    faltando = [c for c in ESTRUTURA if not (RAIZ / c).is_file()]
    assert not faltando, "Falta na estrutura padrão (framework, 15.8): " + ", ".join(faltando)


def test_requirements_com_pytest_bandit_e_versoes_fixas():
    linhas = [linha.split("#")[0].strip() for linha in (RAIZ / "requirements.txt").read_text(encoding="utf-8").splitlines()]
    linhas = [linha for linha in linhas if linha and not linha.startswith("-")]
    for pacote in ("pytest", "bandit", "ruff", "pip-audit"):
        assert any(linha.startswith(pacote + "==") for linha in linhas), f"{pacote} precisa estar no requirements.txt"
    soltas = [linha for linha in linhas if "==" not in linha]
    assert not soltas, "Dependência sem versão fixa (use ==): " + ", ".join(soltas)


def test_segredos_e_configuracao_pessoal_fora_do_git():
    regras = (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()
    for regra in [".env*", "!.env.example", ".claude/settings.local.json"]:
        assert regra in regras, f"Falta no .gitignore: {regra}"


def test_modelo_limpo_pela_regra_16():
    """O próprio modelo passa na regra 16 e no ruff: o passo ativo tem proposta e nada no código é remendo."""
    passo = subprocess.run([sys.executable, str(RAIZ / ".claude/hooks/trava.py"), "conferir-passo", str(RAIZ)],
                           capture_output=True, text=True, check=False)
    assert passo.returncode == 0, passo.stderr
    lint = subprocess.run([sys.executable, "-m", "ruff", "check", "--quiet", "."], cwd=RAIZ,
                          capture_output=True, text=True, check=False)
    assert lint.returncode == 0, lint.stdout


# ---- árvore do projeto (framework, 15.8; decisão de 30/12/2026)

ARQUIVOS = ["AGENTS.md", "CLAUDE.md", "README.md", "requirements.txt", "pyproject.toml", "docs/historico.md",
            "docs/pendencias.md", ".claude/hooks/trava.py", "db/migrations/0001_estado.sql", "docs/data/.gitkeep",
            "docs/decisoes/README.md", "docs/plans/README.md", "docs/evals/rodadas/.gitkeep", "docs/auditorias/.gitkeep",
            "scripts/conferir_arvore.py", "app/maquina.py", "tests/casos/01_feliz.json"]


def arvore(raiz: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(RAIZ / "scripts/conferir_arvore.py"), "--raiz", str(raiz)],
                          capture_output=True, text=True, encoding="utf-8", check=False)


def criar(raiz: Path, *arquivos: str) -> None:
    for a in arquivos:
        (raiz / a).parent.mkdir(parents=True, exist_ok=True)
        (raiz / a).write_text("", encoding="utf-8")


@pytest.fixture()
def projeto(tmp_path: Path) -> Path:
    criar(tmp_path, *ARQUIVOS)
    (tmp_path / ".gitignore").write_text(".venv/\n", encoding="utf-8")
    (tmp_path / "docs/plano-ativo.json").write_text("{}", encoding="utf-8")
    return tmp_path


def test_arvore_do_proprio_modelo():
    r = arvore(RAIZ)
    assert r.returncode == 0, r.stderr


def test_arvore_completa_passa(projeto):
    criar(projeto, "Dockerfile", ".dockerignore", "docker-compose.prod.yml", "deploy/Caddyfile", ".githooks/pre-commit",
          ".github/workflows/travas.yml", "config/faixas.yaml", "clientes/empresa/PRODUCT.md", "docs/contratos/atender.md",
          "docs/blocks/entrada.md", "tests/test_maquina.py")
    r = arvore(projeto)
    assert r.returncode == 0, r.stderr


@pytest.mark.parametrize("solto", ["rascunho.md", "app_old/maquina.py", "src/maquina.py", "supabase/migrations/1.sql",
                                   "docs/anotacoes.md", "docs/backup/plano.md", ".env.producao"])
def test_arvore_recusa_o_que_esta_fora(projeto, solto):
    criar(projeto, solto)
    r = arvore(projeto)
    assert r.returncode == 1 and "fora da árvore" in r.stderr


@pytest.mark.parametrize("falta", ["README.md", ".gitignore", "docs/plano-ativo.json", "db/migrations/0001_estado.sql",
                                   "docs/auditorias/.gitkeep", "tests/casos/01_feliz.json", "app/maquina.py"])
def test_arvore_recusa_o_que_falta(projeto, falta):
    (projeto / falta).unlink()
    r = arvore(projeto)
    assert r.returncode == 1 and falta.rsplit("/", 1)[0] in r.stderr


def test_arvore_aceita_o_que_o_plano_declara(projeto):
    criar(projeto, "docs/tela/mockup.html")
    assert arvore(projeto).returncode == 1
    (projeto / "docs/plano-ativo.json").write_text(json.dumps({"arvore_do_projeto": ["docs/tela/"]}), encoding="utf-8")
    assert arvore(projeto).returncode == 0


def test_arvore_exige_venv_fora_do_git_e_uma_configuracao_so_do_pytest(projeto):
    (projeto / ".gitignore").write_text("logs/\n", encoding="utf-8")
    criar(projeto, "pytest.ini")
    r = arvore(projeto)
    assert r.returncode == 1 and ".venv" in r.stderr and "pytest.ini" in r.stderr


# ---- framework dentro do projeto (framework, 15.8; decisão de 30/12/2026)

FRAMEWORK = RAIZ.parents[1]  # no framework-chatbot, o modelo mora em modelos/execucao/


def trazer(projeto: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(RAIZ / "scripts/trazer_framework.py"), *args, "--projeto", str(projeto)],
                          capture_output=True, text=True, encoding="utf-8", check=False)


def comitar(origem: Path) -> str:
    git = ["git", "-c", "user.name=Teste", "-c", "user.email=teste@exemplo.com"]
    for comando in (["add", "-A"], ["commit", "-q", "-m", "x"]):
        subprocess.run([*git, *comando], cwd=origem, check=True, capture_output=True)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=origem, check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture()
def origem(tmp_path: Path) -> Path:
    pasta = tmp_path / "framework-chatbot"
    criar(pasta, "docs/partes/00-como-usar.md", "docs/partes/08-estado-da-conversa.md", "blocos/maquina.md",
          "diagramas/canvas-chatbot.excalidraw.json", "diagramas/canvas-chatbot.png")
    (pasta / "docs/partes/08-estado-da-conversa.md").write_text("# Estado\nlinha\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=pasta, check=True)
    comitar(pasta)
    return pasta


@pytest.fixture()
def com_framework(tmp_path: Path, origem: Path) -> Path:
    projeto = tmp_path / "chatbot"
    projeto.mkdir()
    r = trazer(projeto, str(origem))
    assert r.returncode == 0, r.stderr
    return projeto


def test_framework_do_proprio_projeto_conferido():
    r = trazer(RAIZ, "--conferir")
    assert r.returncode == 0, r.stderr


def test_copia_traz_partes_blocos_quadros_e_o_commit(com_framework, origem):
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=origem, check=True, capture_output=True, text=True).stdout.strip()
    pasta = com_framework / "docs/framework"
    copiados = {a.relative_to(pasta).as_posix() for a in pasta.rglob("*") if a.is_file()}
    assert copiados == {"VERSAO", "00-como-usar.md", "08-estado-da-conversa.md", "blocos/maquina.md",
                        "diagramas/canvas-chatbot.excalidraw.json"}
    assert f"framework-chatbot {commit}" in (pasta / "VERSAO").read_text(encoding="utf-8")
    assert trazer(com_framework, "--conferir").returncode == 0


def test_projeto_sem_o_framework_e_recusado(tmp_path):
    r = trazer(tmp_path, "--conferir")
    assert r.returncode == 1 and "docs/framework/ não existe" in r.stderr


def test_copia_sem_versao_e_recusada(com_framework):
    (com_framework / "docs/framework/VERSAO").unlink()
    r = trazer(com_framework, "--conferir")
    assert r.returncode == 1 and "VERSAO" in r.stderr


@pytest.mark.parametrize("mexer", ["editar", "acrescentar", "apagar"])
def test_copia_mudada_a_mao_e_recusada(com_framework, mexer):
    parte = com_framework / "docs/framework/08-estado-da-conversa.md"
    if mexer == "editar":
        parte.write_text("# Estado\noutra\n", encoding="utf-8")
    elif mexer == "acrescentar":
        parte.with_name("99-minha.md").write_text("x", encoding="utf-8")
    else:
        parte.unlink()
    r = trazer(com_framework, "--conferir")
    assert r.returncode == 1 and "não se edita" in r.stderr


def test_fim_de_linha_do_windows_nao_conta_como_mudanca(com_framework):
    parte = com_framework / "docs/framework/08-estado-da-conversa.md"
    parte.write_bytes(b"# Estado\r\nlinha\r\n")
    assert trazer(com_framework, "--conferir").returncode == 0


def test_trazer_de_novo_tira_o_que_saiu_do_framework(com_framework, origem):
    (origem / "docs/partes/00-como-usar.md").unlink()
    novo = comitar(origem)
    assert trazer(com_framework, str(origem)).returncode == 0
    assert not (com_framework / "docs/framework/00-como-usar.md").exists()
    assert novo in (com_framework / "docs/framework/VERSAO").read_text(encoding="utf-8")


def test_origem_com_mudanca_sem_commit_e_recusada_e_a_copia_fica(com_framework, origem):
    (origem / "blocos/maquina.md").write_text("mudou", encoding="utf-8")
    r = trazer(com_framework, str(origem))
    assert r.returncode != 0 and "sem commit" in r.stderr
    assert trazer(com_framework, "--conferir").returncode == 0


def test_texto_do_framework_na_raiz_de_docs_e_recusado(projeto):
    """Uma cópia só: a de docs/framework/. O texto solto de antes envelhece ao lado dela."""
    criar(projeto, "docs/framework-chatbot.md")
    r = arvore(projeto)
    assert r.returncode == 1 and "docs/framework-chatbot.md" in r.stderr


@pytest.mark.skipif(not (FRAMEWORK / "FRAMEWORK.md").is_file(), reason="só no repositório do framework")
def test_partes_e_prompts_sao_os_do_framework():
    r = subprocess.run([sys.executable, str(FRAMEWORK / "scripts/dividir_framework.py"), "--conferir"],
                       capture_output=True, text=True, encoding="utf-8", check=False)
    assert r.returncode == 0, r.stderr


@pytest.mark.skipif(not (FRAMEWORK / "scripts/diagramas").is_dir(), reason="só no repositório do framework")
@pytest.mark.parametrize("quadro", ["canvas", "fluxo"])
def test_quadro_e_o_que_o_gerador_desenha(quadro, tmp_path):
    """Mão no .excalidraw.json se perde na próxima geração. O gerador também recusa texto fora da caixa e caixa sobreposta."""
    codigo = f"import {quadro}_chatbot, pathlib; {quadro}_chatbot.desenhar().gravar(pathlib.Path({str(tmp_path)!r}), previa=False)"
    r = subprocess.run([sys.executable, "-c", codigo], cwd=FRAMEWORK / "scripts/diagramas", capture_output=True, text=True,
                       encoding="utf-8", check=False, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    assert r.returncode == 0, r.stderr
    nome = f"{quadro}-chatbot.excalidraw.json"
    assert (tmp_path / nome).read_text(encoding="utf-8") == (FRAMEWORK / "diagramas" / nome).read_text(encoding="utf-8")


@pytest.mark.skipif(not (FRAMEWORK / "scripts/diagramas").is_dir(), reason="só no repositório do framework")
@pytest.mark.parametrize("defeito", ["q.caixa(0, 0, 100, 'a'); q.caixa(50, 10, 100, 'b')", "q.caixa(0, 0, 60, 'palavramuitocomprida')"])
def test_gerador_recusa_quadro_com_defeito(defeito, tmp_path):
    codigo = f"import quadro, pathlib; q = quadro.Quadro('x'); {defeito}; q.gravar(pathlib.Path({str(tmp_path)!r}), previa=False)"
    r = subprocess.run([sys.executable, "-c", codigo], cwd=FRAMEWORK / "scripts/diagramas", capture_output=True, text=True,
                       encoding="utf-8", check=False, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    assert r.returncode != 0 and ("sobrepostas" in r.stderr or "fora da caixa" in r.stderr)
