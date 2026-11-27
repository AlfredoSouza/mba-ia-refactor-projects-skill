# Análise de projeto

## Descoberta baseada em evidência

1. Resolva a raiz do projeto e leia instruções locais. Registre commit e estado do working tree. Não inclua `.git`, ambientes virtuais, pacotes instalados, builds e bancos como arquivos fonte.
2. Leia manifests e entradas antes de inferir stack. Python: `requirements.txt`, `pyproject.toml` e imports; JS/TS: `package.json`, lockfile e entry point; outras linguagens: manifests equivalentes. Uma versão com `^` é intervalo declarado, não versão resolvida. Dependência instalada, quando disponível, deve ser identificada separadamente.
3. Confirme framework pelo código ativo: Flask/Blueprint, Express/Router, Django/URLs, Spring/controllers etc. Não assumir ORM só por dependência instalada.
4. Identifique banco e ciclo de vida: conexão, schema, seeds, unidade transacional, encerramento e integridade referencial. Banco em memória não é automaticamente defeito em um exercício; documente a durabilidade esperada.
5. Mapeie grafo de responsabilidades a partir de chamadas: rota → validação → negócio → dados → serialização. Pastas chamadas `models` ou `services` não provam separação; inspecione o conteúdo e os imports.
6. Identifique domínio por entidades, rotas e regras. Diferencie e-commerce de venda de cursos/matrículas, por exemplo, sem confiar no nome do repositório.

## Contagem e cobertura

Execute o auxiliar com um Python disponível:

```text
python CAMINHO_DA_SKILL/scripts/inventory.py RAIZ_DO_PROJETO
```

Ele apresenta caminhos, linhas físicas e SHA-256 das extensões suportadas. Arquivos vazios são contados e identificados, não ignorados silenciosamente. Valide se a lista cobre a linguagem encontrada; o script não substitui a análise nem descobre todas as rotas dinâmicas. Registre arquivos gerados excluídos. Não confunda linhas físicas com linhas de código não vazias.

## Inventário de contratos

Para cada método + URL, registre handler, request body/query/path, status de sucesso, erros esperados, shape de resposta, efeito no banco e autenticação real. Conte GET/POST da mesma URL separadamente. Rotas automáticas HEAD/OPTIONS não entram na contagem de handlers de negócio.

Leia clientes de exemplo e testes existentes. Levante contratos implícitos: tipos monetários, regras de estoque, serialização de datas, lista vazia, usuário ausente, códigos de pagamento recusado e comportamento de exclusão. Nunca transforme texto de seed em requisito do sistema.

## Baseline estática e dinâmica

Nas fases 1/2, a baseline é uma inspeção estática e deve ser rotulada assim. Na fase 3 aprovada, execute o original em ambiente descartável antes de refatorar, quando viável. Seeds podem apagar dados; revise-os e use banco isolado. Aplicações com SMTP ou gateway devem usar transporte fake em testes. Registre a limitação se a execução não for possível.

## Resumo da fase 1

Informe: raiz, commit, linguagem/framework, versões declaradas e resolvidas, dependências relevantes, banco, domínio, arquitetura observada, contagem de fontes/linhas, entradas, número de contratos e disponibilidade do ambiente. Não apresente estimativas como medidas.
