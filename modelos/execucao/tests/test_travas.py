"""T4: prova de cada trava (framework, seção 15). Cada teste roda a trava de verdade, com a mesma entrada JSON que
o Claude Code manda ao hook, numa cópia do projeto. Trava que não bloqueia aqui não está protegendo nada.

Rodar: python -m pytest -q tests/test_travas.py
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
TRAVA = ".claude/hooks/trava.py"


@pytest.fixture()
def projeto(tmp_path: Path) -> Path:
    for item in [".claude", ".githooks", "docs", "config", "CLAUDE.md", "AGENTS.md", "pyproject.toml"]:
        origem = RAIZ / item
        destino = tmp_path / item
        shutil.copytree(origem, destino) if origem.is_dir() else shutil.copy(origem, destino)
    return tmp_path


def rodar(projeto: Path, uso: str, entrada: dict) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(projeto / TRAVA), uso], input=json.dumps(entrada),
                          capture_output=True, text=True, cwd=projeto,
                          env={"CLAUDE_PROJECT_DIR": str(projeto), "PATH": ""}, check=False)


def editar(projeto: Path, caminho: str) -> subprocess.CompletedProcess:
    return rodar(projeto, "editar", {"tool_name": "Write", "tool_input": {"file_path": caminho}})


def comando(projeto: Path, cmd: str) -> subprocess.CompletedProcess:
    return rodar(projeto, "comando", {"tool_name": "Bash", "tool_input": {"command": cmd}})


def plano(projeto: Path) -> dict:
    return json.loads((projeto / "docs/plano-ativo.json").read_text(encoding="utf-8"))


def gravar_plano(projeto: Path, p: dict) -> None:
    (projeto / "docs/plano-ativo.json").write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")


# ---- T2: escopo das edições

def test_edicao_no_escopo_do_passo_passa(projeto):
    assert editar(projeto, "app/servico.py").returncode == 0


def test_edicao_fora_do_escopo_bloqueia(projeto):
    r = editar(projeto, "app/maquina.py")
    assert r.returncode == 2 and "fora do escopo" in r.stderr


@pytest.mark.parametrize("protegido", ["docs/plano-ativo.json", "CLAUDE.md", ".claude/settings.json",
                                       ".claude/hooks/trava.py", ".githooks/pre-commit",
                                       ".github/workflows/travas.yml"])
def test_agente_nao_mexe_no_plano_nem_nas_travas(projeto, protegido):
    r = editar(projeto, protegido)
    assert r.returncode == 2 and "protegido" in r.stderr


def test_caminho_absoluto_e_fora_do_projeto(projeto):
    assert editar(projeto, str(projeto / "app/servico.py")).returncode == 0
    assert editar(projeto, "../outro/arquivo.py").returncode == 2


def test_passo_ativo_ja_implementado_nada_se_edita(projeto):
    p = plano(projeto)
    p["passos"][1]["estado"] = "implementado"
    gravar_plano(projeto, p)
    assert editar(projeto, "app/servico.py").returncode == 2


def test_falha_fechada_com_plano_ilegivel(projeto):
    (projeto / "docs/plano-ativo.json").write_text("{ quebrado", encoding="utf-8")
    r = editar(projeto, "app/servico.py")
    assert r.returncode == 2 and "falha fechada" in r.stderr


def test_falha_fechada_com_entrada_ilegivel(projeto):
    r = subprocess.run([sys.executable, str(projeto / TRAVA), "editar"], input="não é json",
                       capture_output=True, text=True, env={"CLAUDE_PROJECT_DIR": str(projeto), "PATH": ""}, check=False)
    assert r.returncode == 2


def test_estado_fora_dos_quatro_e_invalido(projeto):
    p = plano(projeto)
    p["passos"][2]["estado"] = "em_execucao"  # nome antigo: o plano é recusado e a edição para
    gravar_plano(projeto, p)
    assert editar(projeto, "app/servico.py").returncode == 2


# ---- T2: comandos

@pytest.mark.parametrize("cmd", [
    'git commit --no-verify -m "x"', 'git commit -n -m "x"', "git push --force origin main",
    "git config core.hooksPath /dev/null", "git reset --hard HEAD~3",
    "echo '{}' > docs/plano-ativo.json", "sed -i 's/a/b/' CLAUDE.md", "rm -rf .claude",
    "Remove-Item .githooks/pre-commit",
])
def test_comando_que_contorna_trava_bloqueia(projeto, cmd):
    assert comando(projeto, cmd).returncode == 2


@pytest.mark.parametrize("cmd", ["python -m pytest -q", "git status", 'git commit -m "x"', "cat CLAUDE.md",
                                 "git diff docs/plano-ativo.json"])
def test_comando_comum_passa(projeto, cmd):
    assert comando(projeto, cmd).returncode == 0


# o terminal passa pela mesma trava que a edição

@pytest.mark.parametrize("cmd", [
    "sed -i 's/a/b/' AGENTS.md", "echo x >> AGENTS.md", "echo x > docs/plans/plano.md", "echo x > .git/hooks/pre-commit",
    "cd docs && echo x > plano-ativo.json", "bash -c 'echo x > AGENTS.md'", "echo $(rm AGENTS.md)",
    "cat > AGENTS.md <<'EOF'\nx\nEOF", "git checkout -- AGENTS.md",
])
def test_terminal_nao_escreve_no_protegido(projeto, cmd):
    r = comando(projeto, cmd)
    assert r.returncode == 2 and "protegido" in r.stderr, r.stderr


@pytest.mark.parametrize("cmd", [
    "echo x > app/maquina.py", "touch app/novo.py", "mkdir pasta_nova", "cp app/servico.py app/copia.py",
    "mv app/servico.py app/outro.py", "echo x | tee app/maquina.py", "node -e \"fs.writeFileSync('app/a.js','x')\"",
    "python3 <<EOF\nopen('app/maquina.py', 'w')\nEOF", "find app -name '*.py' -delete", "ls && rm -rf tests",
    "ls | xargs rm", 'rm "$ALVO"', "cat .env.keys", "git -c core.hooksPath=/dev/null commit -m x", "git commit -anm x",
    "python -c \"open('AGENTS.md','w').write('x')\"", "python - <<'EOF'\nopen('AGENTS.md','w').write('x')\nEOF", "rm AGENT*.md",
])
def test_terminal_nao_escreve_fora_do_passo(projeto, cmd):
    assert comando(projeto, cmd).returncode == 2


@pytest.mark.parametrize("cmd", [
    "echo x > app/servico.py", "sed -i 's/a/b/' app/servico.py", "mkdir -p app/verificadores",
    "cat > app/servico.py <<'EOF'\nx > AGENTS.md\nEOF", "echo x >> docs/historico.md",
    "python -m pytest -q 2>&1 | tail -3", "ls app 2>/dev/null", "grep -rn 'a -> b' app", "python -c 'print(1 + 1)'",
    'git commit -m "Ajuste: a -> b em AGENTS.md\n\nPasso: 1\n\nCo-Authored-By: t <t@exemplo.com.br>"',
    "git add app/servico.py && git status", "cp CLAUDE.md app/servico.py",
])
def test_terminal_no_escopo_e_leitura_passam(projeto, cmd):
    r = comando(projeto, cmd)
    assert r.returncode == 0, r.stderr


# ---- o sim é a palavra autorizo, no plano

@pytest.mark.parametrize("texto", ["", "ok", "sim", "pode seguir"])
def test_sem_autorizo_nada_se_escreve(projeto, texto):
    p = plano(projeto)
    p["passos"][1]["autorizacao"] = {"texto": texto, "por": "", "em": ""}
    gravar_plano(projeto, p)
    assert "autorizo" in editar(projeto, "app/servico.py").stderr
    assert "autorizo" in comando(projeto, "echo x > app/servico.py").stderr
    assert comando(projeto, "git status").returncode == 0  # ler continua livre
    for registro in ["docs/decisoes/2026-12-28-algo.md", "docs/historico.md", "docs/pendencias.md", "docs/plans/handoff.md"]:
        assert "autorizo" in editar(projeto, registro).stderr, registro  # nem registro: tudo depende do responsável
        assert "autorizo" in comando(projeto, f"echo x >> {registro}").stderr, registro
    contexto = json.loads(rodar(projeto, "sessao", {}).stdout)["hookSpecificOutput"]["additionalContext"]
    assert "SEM AUTORIZO" in contexto


def test_publicar_exige_estado_autorizado(projeto):
    r = comando(projeto, "git push origin main")
    assert r.returncode == 2 and "autorizado" in r.stderr
    p = plano(projeto)
    p["passos"][1]["estado"] = "validado"
    gravar_plano(projeto, p)
    assert comando(projeto, "git push origin main").returncode == 2  # validado não é autorizado
    p["passos"][1]["estado"] = "autorizado"
    gravar_plano(projeto, p)
    assert comando(projeto, "git push origin main").returncode == 0


# ---- sessão e parada

def test_sessao_mostra_o_passo_ativo(projeto):
    r = rodar(projeto, "sessao", {"hook_event_name": "SessionStart"})
    contexto = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
    assert r.returncode == 0 and "PASSO ATIVO 1" in contexto and "app/servico.py" in contexto


def test_parar_nao_entra_em_laco(projeto):
    assert rodar(projeto, "parar", {"stop_hook_active": True}).returncode == 0


def test_parar_com_verificacao_vermelha_devolve_ao_agente(projeto):
    subprocess.run(["git", "init", "-q"], cwd=projeto, check=False)
    (projeto / "novo.txt").write_text("mudou", encoding="utf-8")
    p = plano(projeto)
    p["verificacao"] = f'"{sys.executable}" -c "import sys; sys.exit(1)"'
    gravar_plano(projeto, p)
    r = subprocess.run([sys.executable, str(projeto / TRAVA), "parar"], input="{}", capture_output=True, text=True,
                       env={"CLAUDE_PROJECT_DIR": str(projeto), "PATH": shutil.os.environ.get("PATH", "")}, check=False)
    assert json.loads(r.stdout)["decision"] == "block"


# ---- conferência (T4/T5)

def test_conferir_aceita_o_modelo(projeto):
    r = subprocess.run([sys.executable, str(projeto / TRAVA), "conferir", str(projeto)], capture_output=True, text=True, check=False)
    assert r.returncode == 0, r.stderr


def conferir(projeto: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(projeto / TRAVA), "conferir", str(projeto)],
                          capture_output=True, text=True, check=False)


def test_conferir_recusa_claude_md_longo(projeto):
    (projeto / "CLAUDE.md").write_text("@AGENTS.md\n" + "linha\n" * 200, encoding="utf-8")
    r = conferir(projeto)
    assert r.returncode == 2 and "linhas (limite 200)" in r.stderr


def test_conferir_soma_o_que_o_claude_md_importa(projeto):
    # importar não reduz o custo: AGENTS.md longo estoura mesmo com CLAUDE.md curto
    (projeto / "AGENTS.md").write_text("linha\n" * 195, encoding="utf-8")
    r = conferir(projeto)
    assert r.returncode == 2 and "limite 200" in r.stderr


def test_conferir_soma_regra_sem_paths_e_ignora_regra_com_paths(projeto):
    regras = projeto / ".claude" / "rules"
    (regras / "sempre.md").write_text("linha\n" * 150, encoding="utf-8")
    assert conferir(projeto).returncode == 2
    (regras / "sempre.md").write_text('---\npaths:\n  - "app/**"\n---\n' + "linha\n" * 150, encoding="utf-8")
    assert conferir(projeto).returncode == 0


def test_conferir_exige_agents_md_importado(projeto):
    (projeto / "CLAUDE.md").write_text("Leia o AGENTS.md antes de tudo.\n", encoding="utf-8")
    r = conferir(projeto)
    assert r.returncode == 2 and "@AGENTS.md" in r.stderr
    (projeto / "AGENTS.md").unlink()
    assert "falta o AGENTS.md" in conferir(projeto).stderr


def test_conferir_recusa_referencia_quebrada_no_mapa(projeto):
    (projeto / "docs" / "pendencias.md").unlink()
    r = conferir(projeto)
    assert r.returncode == 2 and "docs/pendencias.md" in r.stderr


def test_conferir_recusa_plano_aprovado_que_nao_existe(projeto):
    for arq in (projeto / "docs" / "plans").glob("AAAA*"):
        arq.unlink()
    assert "não existe" in conferir(projeto).stderr


# ---- plano que muda é substituído, nunca editado (framework, 15.2; decisão de 30/12/2026)

ANTIGO, NOVO = "2026-01-01-antigo.md", "2026-02-01-novo.md"


def trocar_de_plano(projeto: Path, vale: str, marca_no_antigo: bool = True) -> None:
    planos = projeto / "docs/plans"
    marca = f"**Substituído por `{NOVO}` em 01/02/2026.**" if marca_no_antigo else "Aprovado em 01/01/2026."
    (planos / ANTIGO).write_text(f"# Plano\n\n{marca}\n", encoding="utf-8")
    (planos / NOVO).write_text(f"# Plano novo\n\n**Substitui:** `{ANTIGO}`. Decisão: `docs/decisoes/x.md`.\n", encoding="utf-8")
    p = plano(projeto)
    p["plano"] = f"docs/plans/{vale}"
    gravar_plano(projeto, p)


def contexto_da_sessao(projeto: Path) -> str:
    return json.loads(rodar(projeto, "sessao", {}).stdout)["hookSpecificOutput"]["additionalContext"]


def test_plano_novo_que_substitui_o_antigo_passa(projeto):
    trocar_de_plano(projeto, NOVO)
    r = conferir(projeto)
    assert r.returncode == 0, r.stderr


def test_plano_substituido_nao_pode_ser_o_que_vale(projeto):
    trocar_de_plano(projeto, ANTIGO)
    r = conferir(projeto)
    assert r.returncode == 2 and ANTIGO in r.stderr and f"substituído por {NOVO}" in r.stderr


def test_plano_antigo_sem_a_marca_e_recusado(projeto):
    trocar_de_plano(projeto, NOVO, marca_no_antigo=False)
    r = conferir(projeto)
    assert r.returncode == 2 and "não tem a marca" in r.stderr


def test_marca_que_aponta_plano_que_nao_existe_e_recusada(projeto):
    trocar_de_plano(projeto, NOVO)
    (projeto / "docs/plans/2025-12-01-orfao.md").write_text("# Plano\n\nSubstituído por `sumiu.md`.\n", encoding="utf-8")
    r = conferir(projeto)
    assert r.returncode == 2 and "sumiu.md" in r.stderr


def test_marca_citada_no_corpo_do_plano_nao_conta(projeto):
    trocar_de_plano(projeto, NOVO)
    with (projeto / "docs/plans" / NOVO).open("a", encoding="utf-8") as arq:
        arq.write("\n" * 12 + f"Exemplo: Substituído por `{ANTIGO}`.\n")
    r = conferir(projeto)
    assert r.returncode == 0, r.stderr


def test_sessao_diz_qual_plano_vale_e_qual_ele_substitui(projeto):
    trocar_de_plano(projeto, NOVO)
    texto = contexto_da_sessao(projeto)
    assert f"PLANO QUE VALE: docs/plans/{NOVO}" in texto and f"substitui {ANTIGO}" in texto


def test_sessao_manda_parar_se_o_plano_foi_substituido(projeto):
    trocar_de_plano(projeto, ANTIGO)
    texto = contexto_da_sessao(projeto)
    assert "PARE" in texto and NOVO in texto


def test_agents_md_e_planos_aprovados_sao_protegidos(projeto):
    for caminho in ["AGENTS.md", "docs/plans/2026-12-08-go-live.md"]:
        assert editar(projeto, str(projeto / caminho)).returncode == 2


def test_copia_do_framework_e_protegida(projeto):
    p = plano(projeto)
    p["passos"][0]["arquivos_permitidos"] = ["**"]
    p["passos"][1]["arquivos_permitidos"] = ["**"]
    gravar_plano(projeto, p)
    for caminho in ["docs/framework/08-estado-da-conversa.md", "docs/framework/VERSAO", "scripts/trazer_framework.py"]:
        r = editar(projeto, str(projeto / caminho))
        assert r.returncode == 2 and "responsável" in r.stderr, caminho


def test_sessao_diz_onde_esta_o_framework_e_a_versao(projeto):
    (projeto / "docs/framework").mkdir(exist_ok=True)      # no projeto real a cópia já está lá
    (projeto / "docs/framework/VERSAO").write_text("framework-chatbot " + "a" * 40 + "\n", encoding="utf-8")
    texto = contexto_da_sessao(projeto)
    assert "docs/framework/" in texto and "aaaaaaa" in texto


def test_sessao_avisa_ambiente_diferente_do_requirements(projeto):
    (projeto / "scripts").mkdir()
    shutil.copy(RAIZ / "scripts/auditar.py", projeto / "scripts")
    (projeto / "requirements.txt").write_text("pytest==0.0.1\n", encoding="utf-8")
    texto = contexto_da_sessao(projeto)
    assert "AMBIENTE" in texto and "requirements.txt pede 0.0.1" in texto and "PASSO ATIVO" in texto
    (projeto / "requirements.txt").write_text(f"pytest=={pytest.__version__}\n", encoding="utf-8")
    assert "AMBIENTE" not in contexto_da_sessao(projeto)


@pytest.mark.parametrize("pasta, windows, avisa", [
    ("/home/nome/projeto", False, False), ("/mnt/c/Users/nome/projeto", False, True), ("/mnt/dados/projeto", False, False), ("C:/projeto", True, True)])
def test_sessao_avisa_projeto_fora_do_linux(pasta, windows, avisa):
    codigo = f"import sys; sys.path.insert(0, {str(RAIZ / '.claude/hooks')!r}); import trava; print(trava.fora_do_linux({pasta!r}, {windows}))"
    saida = subprocess.run([sys.executable, "-c", codigo], capture_output=True, text=True, check=True).stdout
    assert ("WSL" in saida) is avisa


def test_hooks_chamam_python3_que_todo_linux_tem():
    """No Ubuntu não há `python` fora do .venv; com onFailure block, a trava bloquearia tudo por não achar o programa."""
    texto = (RAIZ / ".claude/settings.json").read_text(encoding="utf-8")
    assert texto.count('"command": "python3 ') == 4 and '"command": "python ' not in texto


def test_auditoria_roda_pelo_agente_e_nao_se_escreve_a_mao(projeto):
    assert comando(projeto, "python scripts/auditar.py").returncode == 0
    for caminho in ["scripts/auditar.py", "docs/auditorias/CRITERIOS.md", "docs/auditorias/2026-12-30-abc1234.json"]:
        assert "protegido" in editar(projeto, caminho).stderr, caminho
        assert comando(projeto, f"echo x > {caminho}").returncode == 2, caminho


def test_registro_editavel_em_qualquer_passo_autorizado(projeto):
    plano = json.loads((projeto / "docs/plano-ativo.json").read_text(encoding="utf-8"))
    plano["passo_ativo"] = "2"  # passo sem arquivos permitidos: só o registro se edita, e com o autorizo
    passo = next(p for p in plano["passos"] if p["id"] == "2")
    passo["autorizacao"] = {"texto": "autorizo", "por": "Responsável", "em": "2026-12-28"}
    (projeto / "docs/plano-ativo.json").write_text(json.dumps(plano), encoding="utf-8")
    assert editar(projeto, str(projeto / "app/maquina.py")).returncode == 2
    for caminho in ["docs/decisoes/2026-12-08-algo.md", "docs/historico.md", "docs/pendencias.md",
                    "docs/plans/handoff.md"]:
        assert editar(projeto, str(projeto / caminho)).returncode == 0, caminho


# ---- T3: Git

@pytest.fixture()
def repo(projeto: Path) -> Path:
    env = {"PATH": shutil.os.environ.get("PATH", "")}
    for c in (["git", "init", "-q"], ["git", "config", "user.email", "t@t"], ["git", "config", "user.name", "t"],
              ["git", "config", "core.hooksPath", ".githooks"]):
        subprocess.run(c, cwd=projeto, check=True, env=env)
    p = plano(projeto)
    p["verificacao"] = ""
    gravar_plano(projeto, p)
    return projeto


def commit(repo: Path, arquivo: str, msg: str, conteudo: str = "VALOR = 1\n", outros: tuple[str, ...] = ()) -> int:
    for nome in (arquivo, *outros):
        alvo = repo / nome
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(conteudo if nome == arquivo else "{}\n", encoding="utf-8")
        subprocess.run(["git", "add", nome], cwd=repo, check=True)
    env = {k: v for k, v in shutil.os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(["git", "commit", "-q", "-m", msg], cwd=repo, capture_output=True, env=env, check=False).returncode


def test_hook_do_git_chega_com_fim_de_linha_lf_no_windows(tmp_path):
    """Com core.autocrlf=true (padrão do Git no Windows) o shell não roda hook com CRLF, e o commit fica sem trava."""
    origem, clone = tmp_path / "origem", tmp_path / "clone"
    shutil.copytree(RAIZ / ".githooks", origem / ".githooks", ignore=shutil.ignore_patterns("__pycache__"))
    if (RAIZ / ".gitattributes").is_file():
        shutil.copy(RAIZ / ".gitattributes", origem)
    for c in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x"]):
        subprocess.run(["git", *c], cwd=origem, check=True)
    subprocess.run(["git", "clone", "-q", "-c", "core.autocrlf=true", str(origem), str(clone)], check=True)
    for hook in ("pre-commit", "commit-msg"):
        assert b"\r" not in (clone / ".githooks" / hook).read_bytes(), hook


COAUTOR = "Co-Authored-By: t <t@t>"  # o próprio autor do repositório de teste


def test_commit_no_escopo_e_com_passo_passa(repo):
    assert commit(repo, "app/servico.py", f"Ajuste\n\nPasso: 1\n\n{COAUTOR}") == 0


def test_commit_fora_do_escopo_e_recusado(repo):
    assert commit(repo, "app/maquina.py", f"Ajuste\n\nPasso: 1\n\n{COAUTOR}") != 0


def test_commit_sem_o_passo_na_mensagem_e_recusado(repo):
    assert commit(repo, "app/servico.py", f"Ajuste sem passo\n\n{COAUTOR}") != 0


def test_registro_de_decisao_entra_no_commit_de_qualquer_passo(repo):
    assert commit(repo, "docs/decisoes/2026-12-09-algo.md", f"Decisão\n\nPasso: 1\n\n{COAUTOR}") == 0


@pytest.mark.parametrize("msg", [
    "Ajuste\n\nPasso: 1",                                                        # sem co-autoria
    "Ajuste\n\nPasso: 1\n\nCo-Authored-By: Outra Pessoa <o@o>",                  # outro co-autor
    f"Ajuste\n\nPasso: 1\n\n{COAUTOR}\nCo-Authored-By: Claude <noreply@anthropic.com>",  # dois
    f"Ajuste\n\nPasso: 1\n\n{COAUTOR}\nClaude-Session: https://exemplo",          # link de sessão
])
def test_co_autoria_e_so_do_autor(repo, msg):
    assert commit(repo, "app/servico.py", msg) != 0



# ---- regra 16 no commit: proposta com contexto, causa na correção, sem remendo, ruff limpo

def passo_ativo_do(repo: Path, **campos) -> None:
    p = plano(repo)
    ativo = next(x for x in p["passos"] if x["id"] == p["passo_ativo"])
    ativo.update(campos)
    gravar_plano(repo, p)


CAUSA = {"etapa": "1 Carregar contexto", "fronteira": "F3", "rastro": "trace 0f3a"}
MSG = f"Ajuste\n\nPasso: 1\n\n{COAUTOR}"


def test_passo_sem_proposta_recusa_o_commit(repo):
    passo_ativo_do(repo, proposta={"o_que": "algo", "por_que": "", "verificado": "", "testado": "", "impacto": ""})
    assert commit(repo, "app/servico.py", MSG) != 0


@pytest.mark.parametrize("registro", ["docs/auditorias/2026-12-30-abc1234.json", "docs/evals/rodadas/2026-12-30-replay-x.json"])
def test_registro_de_auditoria_e_de_rodada_entra_em_qualquer_passo(repo, registro):
    """O comando grava o registro depois do commit do código; numa correção, ele não traz caso novo."""
    assert commit(repo, registro, MSG, conteudo="{}\n") == 0
    passo_ativo_do(repo, tipo="correcao", causa=CAUSA)
    assert commit(repo, registro, MSG, conteudo="{ }\n") == 0
    assert commit(repo, "app/servico.py", MSG) != 0


def test_sem_autorizo_recusa_todo_commit_inclusive_de_registro(repo):
    passo_ativo_do(repo, autorizacao={"texto": "ok", "por": "", "em": ""})
    assert commit(repo, "docs/decisoes/2026-12-28-algo.md", MSG) != 0
    assert commit(repo, "app/servico.py", MSG) != 0


def test_correcao_sem_causa_e_sem_caso_recusa_o_commit(repo):
    passo_ativo_do(repo, tipo="correcao")
    assert commit(repo, "app/servico.py", MSG) != 0


def test_correcao_com_causa_mas_sem_caso_recusa_o_commit(repo):
    passo_ativo_do(repo, tipo="correcao", causa=CAUSA)
    assert commit(repo, "app/servico.py", MSG) != 0


def test_correcao_com_causa_e_caso_passa(repo):
    p = plano(repo)
    ativo = next(x for x in p["passos"] if x["id"] == p["passo_ativo"])
    ativo.update(tipo="correcao", causa=CAUSA, arquivos_permitidos=[*ativo["arquivos_permitidos"], "tests/casos/**"])
    gravar_plano(repo, p)
    assert commit(repo, "app/servico.py", MSG, outros=("tests/casos/60_erro_novo.json",)) == 0


@pytest.mark.parametrize("conteudo", [
    "VALOR = 1  # FIXME: depois\n",
    "VALOR = 1  # gambiarra para o caso do cliente\n",
    "try:\n    VALOR = int('1')\nexcept ValueError:\n    pass\n",
])
def test_remendo_no_codigo_recusa_o_commit(repo, conteudo):
    assert commit(repo, "app/servico.py", MSG, conteudo=conteudo) != 0


def test_verificacao_do_commit_roda_sem_as_variaveis_do_git(repo):
    """Com GIT_INDEX_FILE do gancho, um teste que cria repositório mexeria no índice deste commit e ficaria vermelho só aqui."""
    (repo / "tests").mkdir(exist_ok=True)
    (repo / "tests/ambiente.py").write_text("import os\nimport sys\n\nsys.exit(any(k.startswith('GIT_') for k in os.environ))\n", encoding="utf-8")
    p = plano(repo)
    p["verificacao"] = "python tests/ambiente.py"
    gravar_plano(repo, p)
    assert commit(repo, "app/servico.py", f"Ajuste\n\nPasso: 1\n\n{COAUTOR}") == 0


def test_ruff_sujo_recusa_o_commit(repo):
    assert commit(repo, "app/servico.py", MSG, conteudo="import os\nVALOR = 1\n") != 0

# ---- sincronia no início da sessão (R0 automático)

def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                   env={"PATH": shutil.os.environ.get("PATH", ""), "HOME": str(cwd),
                        "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})


def _sessao_com_git(projeto: Path) -> str:
    r = subprocess.run([sys.executable, str(projeto / TRAVA), "sessao"], input="{}", capture_output=True, text=True,
                       cwd=projeto, env={"CLAUDE_PROJECT_DIR": str(projeto), "HOME": str(projeto),
                                         "PATH": shutil.os.environ.get("PATH", "")}, check=False)
    assert r.returncode == 0
    return json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]


@pytest.fixture()
def clonado(projeto: Path, tmp_path_factory) -> tuple[Path, Path]:
    remoto = tmp_path_factory.mktemp("remoto")
    _git(remoto, "init", "-q", "--bare", "-b", "main")
    _git(projeto, "init", "-q", "-b", "main")
    _git(projeto, "add", "-A")
    _git(projeto, "commit", "-q", "-m", "inicial")
    _git(projeto, "remote", "add", "origin", str(remoto))
    _git(projeto, "push", "-q", "-u", "origin", "main")
    return projeto, remoto


def test_sessao_sincronizada_nao_avisa(clonado):
    projeto, _ = clonado
    texto = _sessao_com_git(projeto)
    assert "SINCRONIA" not in texto and "PASSO ATIVO" in texto


def test_sessao_avisa_local_atras_do_github(clonado, tmp_path_factory):
    projeto, remoto = clonado
    outra = tmp_path_factory.mktemp("outra_sessao") / "c"
    _git(remoto.parent, "clone", "-q", str(remoto), str(outra))
    (outra / "novo.md").write_text("x", encoding="utf-8")
    _git(outra, "add", "-A")
    _git(outra, "commit", "-q", "-m", "da outra sessão")
    _git(outra, "push", "-q")
    texto = _sessao_com_git(projeto)
    assert "1 commit(s) ATRÁS do GitHub" in texto and texto.index("SINCRONIA") < texto.index("PASSO ATIVO")


def test_sessao_avisa_commit_local_nao_enviado(clonado):
    projeto, _ = clonado
    (projeto / "local.md").write_text("x", encoding="utf-8")
    _git(projeto, "add", "-A")
    _git(projeto, "commit", "-q", "-m", "só local")
    assert "1 commit(s) que não estão no GitHub" in _sessao_com_git(projeto)


def test_sessao_sem_git_ou_sem_remoto_nao_bloqueia(projeto):
    texto = _sessao_com_git(projeto)  # pasta sem repositório
    assert "PASSO ATIVO" in texto
