"""T4, testes de arquitetura do projeto (framework, seções 15.3 e 15.7).

Rodar: python -m pytest -q tests/test_arquitetura.py
"""
from __future__ import annotations

import re
from pathlib import Path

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
             ".vscode/extensions.json"]


def test_estrutura_padrao_do_repositorio():
    faltando = [c for c in ESTRUTURA if not (RAIZ / c).is_file()]
    assert not faltando, "Falta na estrutura padrão (framework, 15.8): " + ", ".join(faltando)


def test_requirements_com_pytest_bandit_e_versoes_fixas():
    linhas = [linha.split("#")[0].strip() for linha in (RAIZ / "requirements.txt").read_text(encoding="utf-8").splitlines()]
    linhas = [linha for linha in linhas if linha and not linha.startswith("-")]
    for pacote in ("pytest", "bandit", "ruff"):
        assert any(linha.startswith(pacote + "==") for linha in linhas), f"{pacote} precisa estar no requirements.txt"
    soltas = [linha for linha in linhas if "==" not in linha]
    assert not soltas, "Dependência sem versão fixa (use ==): " + ", ".join(soltas)


def test_segredos_e_configuracao_pessoal_fora_do_git():
    regras = (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()
    for regra in [".env*", "!.env.example", ".claude/settings.local.json"]:
        assert regra in regras, f"Falta no .gitignore: {regra}"


def test_modelo_limpo_pela_regra_16():
    """O próprio modelo passa na regra 16 e no ruff: o passo ativo tem proposta e nada no código é remendo."""
    import subprocess
    import sys
    passo = subprocess.run([sys.executable, str(RAIZ / ".claude/hooks/trava.py"), "conferir-passo", str(RAIZ)],
                           capture_output=True, text=True, check=False)
    assert passo.returncode == 0, passo.stderr
    lint = subprocess.run([sys.executable, "-m", "ruff", "check", "--quiet", "."], cwd=RAIZ,
                          capture_output=True, text=True, check=False)
    assert lint.returncode == 0, lint.stdout
