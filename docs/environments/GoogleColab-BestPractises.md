# Documento Atualizado: `R&D-Colab-BestPractices.md`

**Base referencial:** *SWEBOK v4* — capítulo 15 (*Software Engineering Documentation*), seção 15.2 (*Documentation Media, Styles, and Structures*), e *SWReq v3* — capítulo 31 (*Improving Your Requirements Processes*), que estabelece que lições aprendidas devem ser documentadas e aplicadas em ciclos futuros.

---

## 1. Propósito

Este documento registra as **melhores práticas oficiais** e lições aprendidas durante a execução de notebooks Colab para validação dos motores do framework FAIRGAME. Ele estabelece o **template padrão** (oficializado em `templatevalidacao_uc.py`) que deve ser seguido em todos os notebooks de validação de UCs, garantindo consistência, reprodutibilidade e evitando problemas comuns de ambiente.

---

## 2. Template Oficial de Validação (3 Células Padrão)

O template abaixo é a **fonte única da verdade** para preparação de notebooks Colab. Todo notebook de validação de UC deve seguir rigorosamente esta estrutura de 3 células.

### 2.1. Célula 1 — Montagem do Drive e Instalação (bash)

```python
# Montar Google Drive
from google.colab import drive
drive.mount('/content/drive')
```

```bash
# Navegar para a raiz do projeto
%cd /content/drive/MyDrive/PROJETOS/ValueOS/R&D/Framework_Exp/fairgame

# Reinstalar o package em modo editável (garante que as alterações nos .py foram carregadas)
!pip install -e . -q

# Verificar instalação
!python -c "import fairgame; print(f'✅ fairgame v{fairgame.__version__} instalado')"
```

**Finalidade:** Garantir que o Google Drive esteja montado, o package esteja instalado na versão mais recente e a instalação seja verificada.

### 2.2. Célula 2 — Gerenciamento de Path e Cache (Python)

```python
import sys
import time

# ==============================================================================
# 1. Ajustar e priorizar caminho correto no sys.path (apontando para pasta 'src')
# ==============================================================================
project_src = "/content/drive/MyDrive/PROJETOS/ValueOS/R&D/Framework_Exp/fairgame/src"
incorrect_path = "/content/drive/MyDrive/PROJETOS/ValueOS/R&D/Framework_Exp/fairgame"
incorrect_parent = "/content/drive/MyDrive/PROJETOS/ValueOS/R&D/Framework_Exp"

# Remover caminhos incorretos
while incorrect_path in sys.path:
    sys.path.remove(incorrect_path)
while incorrect_parent in sys.path:
    sys.path.remove(incorrect_parent)

# Inserir diretório topo
if project_src not in sys.path:
    sys.path.insert(0, project_src)

# ==============================================================================
# 2. Limpeza abrangente do cache de módulos
# ==============================================================================
to_del = [key for key in list(sys.modules.keys()) if "fairgame" in key]
for key in to_del:
    sys.modules.pop(key, None)

print(f"🧹 Cache limpo: {len(to_del)} módulos removidos")
print(f"📂 Path correto: {project_src}")
```

**Finalidade:** Eliminar conflitos de importação e garantir que o código mais recente seja carregado.

### 2.3. Célula 3 — Validação do Motor (Python)

```python
# Imports
from fairgame.contracts.v2 import ...
from fairgame.engines import ...

print("=" * 70)
print("VALIDAÇÃO UC-XX: [Nome do Motor]")
print("=" * 70)

# ... testes de validação específicos do UC ...

print("\n" + "=" * 70)
print("✅ UC-XX.Y VALIDADA COM SUCESSO")
print("=" * 70)
```

**Finalidade:** Executar os testes de validação específicos do UC, seguindo o padrão visual de separadores (`=` para seções principais, `-` para subseções).

---

## 3. Problemas Comuns e Soluções

### 3.1. Conflito de Paths no `sys.path`

**Problema:** O Colab pode ter múltiplos caminhos no `sys.path`, incluindo:
- Caminho do projeto raiz (incorreto para importação)
- Caminho do projeto pai (incorreto)
- Caminho correto (`src/`)

**Sintoma:** `ModuleNotFoundError` ou importação de versão antiga do package.

**Solução:** Implementada na Célula 2 do template oficial (remoção ativa de caminhos incorretos + inserção de `src/`).

### 3.2. Cache de Módulos Corrompido

**Problema:** Após reinstalar o package (`pip install -e .`), o cache de módulos do Python pode manter referências antigas.

**Sintoma:** Comportamento inconsistente, métodos novos não encontrados, ou uso de código desatualizado.

**Solução:** Implementada na Célula 2 do template oficial (limpeza abrangente com `sys.modules.pop()` para todos os módulos contendo "fairgame").

### 3.3. Conflito de Memória com NumPy

**Problema:** O Colab pode ter conflitos de memória com NumPy quando o depurador está ativo ou após múltiplas reinstalações.

**Sintoma:** `ImportError: cannot load module more than once per process`

**Solução:**
1. Desativar o depurador do Colab (ícone de bug 🐛)
2. Reiniciar o runtime (Menu: Tempo de execução → Reiniciar sessão)
3. Executar em subprocesso isolado se necessário:
```python
import subprocess
import sys
result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/test_xxx.py", "-v"],
    capture_output=True,
    text=True
)
print(result.stdout)
```

### 3.4. Asserts de Ponto Flutuante

**Problema:** Comparação direta de floats (`assert a == b`) falha por precisão numérica.

**Sintoma:** Testes falham mesmo quando os valores são matematicamente equivalentes.

**Solução:** Usar `math.isclose()` ou tolerâncias explícitas:
```python
import math

# ERRADO
assert result.vfe == expected_vfe
assert sum(result.posterior_beliefs) == 1.0

# CORRETO (tolerância absoluta para valores próximos de zero)
assert abs(result.vfe - expected_vfe) < 1e-9

# CORRETO (tolerância relativa para valores não-nulos)
assert math.isclose(sum(result.posterior_beliefs), 1.0, abs_tol=1e-6)
```

### 3.5. Validação de Massa Sintética

**Problema:** Ground truth calculado manualmente pode estar incorreto (ex: UC-04, Cenários 3c e 3f de Cournot).

**Sintoma:** Testes falham porque os valores esperados estão errados, não o motor.

**Solução:**
- Derivar ground truth analiticamente (ex: FOC para Cournot)
- Validar matrizes de probabilidade (soma das linhas = 1.0 com tolerância)
- Usar cálculo dinâmico quando possível
- Validar massa sintética antes dos testes:
```python
def validate_aif_matrices(matrices):
    for row in matrices.A:
        assert math.isclose(sum(row), 1.0, abs_tol=1e-6)
```

---

## 4. Checklist de Validação

Antes de executar qualquer notebook de validação:

- [ ] Runtime reiniciado (se houve reinstalação de package)
- [ ] Depurador do Colab desativado
- [ ] Célula 1 executada (montagem do Drive + instalação)
- [ ] Célula 2 executada (gerenciamento de path + cache)
- [ ] Caminho correto (`src/`) inserido no `sys.path`
- [ ] Caminhos incorretos removidos do `sys.path`
- [ ] Cache de módulos limpo
- [ ] Package instalado em modo editável (`pip install -e .`)
- [ ] Célula 3 segue o template visual (separadores `=` e `-`)

---

## 5. Histórico de Problemas Resolvidos

| Data | UC | Problema | Solução |
|---|---|---|---|
| 2026-12-17 | UC-02 | Conflito de memória com NumPy | Reiniciar runtime + subprocesso isolado |
| 2026-12-17 | UC-03 | Cache de módulos corrompido | Limpeza abrangente com `sys.modules.pop()` |
| 2026-12-17 | UC-04 | Conflito de paths no `sys.path` | Remoção ativa de caminhos incorretos |
| 2026-12-17 | UC-04 | Ground truth incorreto (Cournot n≥3) | Re-derivação analítica via FOC |
| 2026-12-17 | UC-04 | `SyntaxWarning` em docstrings | Uso de raw strings (`r"""..."""`) |
| 2026-12-21 | UC-05 | Padronização de notebooks | Criação do template oficial (`templatevalidacao_uc.py`) |

---

## 6. Regras para Asserts de Ponto Flutuante (Obrigatórias)

Conforme lições aprendidas dos UCs anteriores, **todos os asserts de float devem usar `math.isclose()` ou tolerância explícita**:

| Situação | Padrão Correto |
|---|---|
| Valor próximo de zero | `abs(result - expected) < 1e-9` |
| Valor não-nulo | `math.isclose(result, expected, rel_tol=1e-6)` |
| Soma de probabilidades | `math.isclose(sum(values), 1.0, abs_tol=1e-6)` |
| Matrizes de probabilidade | `math.isclose(sum(row), 1.0, abs_tol=1e-6)` para cada linha |
| Reprodutibilidade | `math.isclose(r1.vfe, r2.vfe, rel_tol=1e-9)` |

---

## 7. Convenções Visuais para Output

Para manter consistência nos outputs dos notebooks de validação:

| Elemento | Padrão |
|---|---|
| Separador principal | `"=" * 70` |
| Separador de subseção | `"-" * 70` |
| Título de validação | `"VALIDAÇÃO UC-XX.Y: [Nome do Motor]"` |
| Indicador de sucesso | `"✅"` |
| Indicador de falha | `"❌"` |
| Indicador de informação | `"📦"`, `"🧹"`, `"📂"`, `"🚀"` |

---

## 8. Rastreabilidade

| Decisão | Artefato de Origem | Artefato de Destino |
|---|---|---|
| Template oficial de 3 células | `templatevalidacao_uc.py` | Seção 2 |
| Lições aprendidas UC-02 a UC-05 | Histórico de execução | Seções 3, 5 |
| Regras de asserts de float | UC-04 (Cournot), UC-05 (AIF) | Seção 6 |
| Convenções visuais | UC-01 a UC-05 | Seção 7 |

---

## 9. Aprovação

Este documento substitui integralmente a versão anterior do `R&D-Colab-BestPractices.md`, incorporando:
- Template oficial de 3 células (oficializado em `templatevalidacao_uc.py`)
- Lições aprendidas do UC-05 (padronização de notebooks)
- Regras obrigatórias para asserts de ponto flutuante
- Convenções visuais para output
- Histórico atualizado de problemas resolvidos

Todo notebook de validação de UC deve seguir rigorosamente o template da Seção 2.
