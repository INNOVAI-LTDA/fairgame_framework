# Registro de Ajustes e Melhores Práticas para Notebooks Colab

**Base referencial:** *SWEBOK v4* — capítulo 15 (*Software Engineering Documentation*), seção 15.2 (*Documentation Media, Styles, and Structures*), e *SWReq v3* — capítulo 31 (*Improving Your Requirements Processes*), que estabelece que lições aprendidas devem ser documentadas e aplicadas em ciclos futuros.

---

## 1. Ajustes Identificados no Notebook UC-04

Analisando o arquivo `uc04.py`, identifico dois ajustes críticos que foram necessários para garantir o funcionamento correto no Colab:

### 1.1. Gerenciamento Robusto do `sys.path`

**Problema:** O Colab pode ter múltiplos caminhos conflitantes no `sys.path`, causando importações incorretas ou falhas de módulo.

**Solução implementada:**
```python
# 1. Ajustar e priorizar caminho correto no sys.path (apontando para pasta 'src')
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
```

**Lição aprendida:** Em vez de apenas inserir o path correto, é necessário **remover ativamente** caminhos incorretos que podem causar conflitos.

### 1.2. Limpeza Abrangente do Cache de Módulos

**Problema:** O cache de módulos do Python pode manter referências antigas, causando comportamento inconsistente após reinstalação do package.

**Solução implementada:**
```python
to_del = [key for key in list(sys.modules.keys()) if "fairgame" in key]
for key in to_del:
    sys.modules.pop(key, None)
```

**Lição aprendida:** Usar uma abordagem mais agressiva de limpeza, removendo **todos** os módulos que contenham "fairgame" no nome, não apenas os que começam com "fairgame".

---

## 2. Template Padrão para Notebooks Colab (Próximos UCs)

Com base nos ajustes acima, estabeleço o seguinte template padrão para validação de motores nos próximos UCs:

### Célula 1 — Instalação e Setup de Path

```bash
# Navegar para a raiz do projeto
%cd /content/drive/MyDrive/PROJETOS/ValueOS/R&D/Framework_Exp/fairgame

# Reinstalar o package em modo editável
!pip install -e . -q

# Verificar instalação
!python -c "import fairgame; print(f'✅ fairgame v{fairgame.__version__} instalado')"
```

### Célula 2 — Gerenciamento de Path e Cache (NOVO PADRÃO)

```python
import sys

# 1. Ajustar e priorizar caminho correto no sys.path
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

# 2. Limpeza abrangente do cache de módulos
to_del = [key for key in list(sys.modules.keys()) if "fairgame" in key]
for key in to_del:
    sys.modules.pop(key, None)

print(f"🧹 Cache limpo: {len(to_del)} módulos removidos")
print(f"📂 Path correto: {project_src}")
```

### Célula 3 — Validação do Motor

```python
# Imports
from fairgame.contracts.v2 import ...
from fairgame.engines import ...

print("=" * 70)
print("VALIDAÇÃO UC-XX: [Nome do Motor]")
print("=" * 70)

# ... testes de validação ...
```

---

## 3. Documento de Lições Aprendidas: `R&D-Colab-BestPractices.md`

Crie o arquivo `R&D-Colab-BestPractices.md` com o seguinte conteúdo:

```markdown
# Melhores Práticas para Notebooks Colab — Framework FAIRGAME

**Base referencial:** *SWEBOK v4* — capítulo 15 (*Software Engineering Documentation*), e *SWReq v3* — capítulo 31 (*Improving Your Requirements Processes*).

---

## 1. Propósito

Este documento registra as melhores práticas e lições aprendidas durante a execução de notebooks Colab para validação dos motores do framework FAIRGAME. O objetivo é garantir consistência, reprodutibilidade e evitar problemas comuns de ambiente.

---

## 2. Problemas Comuns e Soluções

### 2.1. Conflito de Paths no `sys.path`

**Problema:** O Colab pode ter múltiplos caminhos no `sys.path`, incluindo:
- Caminho do projeto raiz (incorreto para importação)
- Caminho do projeto pai (incorreto)
- Caminho correto (`src/`)

**Sintoma:** `ModuleNotFoundError` ou importação de versão antiga do package.

**Solução:**
```python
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
```

### 2.2. Cache de Módulos Corrompido

**Problema:** Após reinstalar o package (`pip install -e .`), o cache de módulos do Python pode manter referências antigas.

**Sintoma:** Comportamento inconsistente, métodos novos não encontrados, ou uso de código desatualizado.

**Solução:**
```python
# Limpeza abrangente (remove todos os módulos que contenham "fairgame")
to_del = [key for key in list(sys.modules.keys()) if "fairgame" in key]
for key in to_del:
    sys.modules.pop(key, None)
```

### 2.3. Conflito de Memória com NumPy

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

---

## 3. Template Padrão para Notebooks de Validação

### Célula 1 — Instalação

```bash
%cd /content/drive/MyDrive/PROJETOS/ValueOS/R&D/Framework_Exp/fairgame
!pip install -e . -q
!python -c "import fairgame; print(f'✅ fairgame v{fairgame.__version__} instalado')"
```

### Célula 2 — Gerenciamento de Path e Cache

```python
import sys

# 1. Ajustar e priorizar caminho correto no sys.path
project_src = "/content/drive/MyDrive/PROJETOS/ValueOS/R&D/Framework_Exp/fairgame/src"
incorrect_path = "/content/drive/MyDrive/PROJETOS/ValueOS/R&D/Framework_Exp/fairgame"
incorrect_parent = "/content/drive/MyDrive/PROJETOS/ValueOS/R&D/Framework_Exp"

while incorrect_path in sys.path:
    sys.path.remove(incorrect_path)
while incorrect_parent in sys.path:
    sys.path.remove(incorrect_parent)

if project_src not in sys.path:
    sys.path.insert(0, project_src)

# 2. Limpeza abrangente do cache de módulos
to_del = [key for key in list(sys.modules.keys()) if "fairgame" in key]
for key in to_del:
    sys.modules.pop(key, None)

print(f"🧹 Cache limpo: {len(to_del)} módulos removidos")
print(f"📂 Path correto: {project_src}")
```

### Célula 3 — Validação do Motor

```python
# Imports
from fairgame.contracts.v2 import ...
from fairgame.engines import ...

print("=" * 70)
print("VALIDAÇÃO UC-XX: [Nome do Motor]")
print("=" * 70)

# ... testes de validação ...
```

---

## 4. Checklist de Validação

Antes de executar qualquer notebook de validação:

- [ ] Runtime reiniciado (se houve reinstalação de package)
- [ ] Depurador do Colab desativado
- [ ] Caminho correto (`src/`) inserido no `sys.path`
- [ ] Caminhos incorretos removidos do `sys.path`
- [ ] Cache de módulos limpo
- [ ] Package instalado em modo editável (`pip install -e .`)

---

## 5. Histórico de Problemas Resolvidos

| Data | UC | Problema | Solução |
|---|---|---|---|
| 2026-12-17 | UC-02 | Conflito de memória com NumPy | Reiniciar runtime + subprocesso isolado |
| 2026-12-17 | UC-03 | Cache de módulos corrompido | Limpeza abrangente com `sys.modules.pop()` |
| 2026-12-17 | UC-04 | Conflito de paths no `sys.path` | Remoção ativa de caminhos incorretos |

---

## 6. Aprovação

Este documento deve ser consultado antes de executar qualquer notebook de validação de motor no Colab. Atualizações devem ser feitas conforme novos problemas forem identificados e resolvidos.
```