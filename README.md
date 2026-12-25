# Do Assobio ao Lançamento

[Português](README.md) · [English](README.en.md) · [Español](README.es.md)

![Do Assobio ao Lançamento](guia/assets/banner.jpg)

[Guia](https://inematds.github.io/musica-com-ia/guia/)

🎬 Vídeo: https://www.youtube.com/watch?v=M9lFX5_Y_hk

Você fez a faixa. Quais documentos e declarações ainda faltam?

[Construir do zero: PLAYBOOK](PLAYBOOK.md) · [Políticas e roteiro oficial](docs/POLITICAS.md)

## Para que serve este kit

Conferir localmente uma ficha JSON e a estrutura do WAV PCM fornecido por você. Python 3.10+ e biblioteca padrão, sem dependências, rede, credenciais ou reprodução de áudio.

## Passo para uma IA

“Leia README, PLAYBOOK e checar.py. Execute os testes locais. Revise minha ficha como texto, indique lacunas e separe fatos declarados de evidências verificadas. Não gere, toque, modifique ou reproduza áudio; não conecte serviços, use APIs ou publique. Não conclua direitos.”

## Quanto custa

O guia e o kit são grátis, e o checador roda no seu computador sem gastar IA. Você só paga a ferramenta de música, o chat de IA ou a distribuidora que escolher. No Suno, o uso comercial pede download em plano pago. Confira o preço no site oficial.

- **🧠 IA:** Se você quiser, a IA da sua assinatura lê a ficha e aponta lacunas. Criar ou editar a faixa no site de música gasta o limite da sua conta lá.
- **⚙️ Programa, sem IA:** O checador confere a ficha, os documentos e o arquivo WAV no seu computador. Só precisa de Python, sem internet e sem chave.

## O que vem no kit

- `checar.py`: CLI em português, somente leitura.
- `exemplos/ficha.json`: manifesto fictício, propositalmente pendente; não acompanha faixa nem comprovantes.
- `tests/test_checar.py`: testes com silêncio temporário, criado apenas durante os testes.
- `docs/POLITICAS.md`: tabela datada e passos pelas páginas oficiais.
- `PLAYBOOK.md`: reconstrução autocontida a partir de pasta vazia.

Três visões disponíveis: trilha no guia, playbook de implementação e kit local.

## Instalação técnica

Tenha Python 3.10 ou superior. Na pasta do kit, confira:

```bash
python3 --version
python3 -m unittest discover -s tests -v
python3 checar.py exemplos/ficha.json
```

O último comando termina com código 1: o exemplo é demonstrativo, seus documentos e WAV não existem.

## O processo, do início ao fim

1. 🧠 Você lê políticas e separa documentos: `cat docs/POLITICAS.md`.
2. 🧠 Você copia a ficha: `cp exemplos/ficha.json minha-ficha.json`. Edite seus dados e caminhos; marque `demonstrativo: false` somente em ficha real.
3. ⚙️ Script confere: `python3 checar.py minha-ficha.json`.
4. 🧠 Você revisa documentos e conteúdo, usando a seção de revisão humana exibida pelo comando. Reexecute o mesmo comando após corrigir a ficha.
5. 🧠 Você decide próximos passos nas páginas oficiais. Não há comando de publicação neste kit.

## Contrato da ficha e limites

Todos os campos do exemplo são obrigatórios; campos desconhecidos são rejeitados. Textos devem ser não vazios, booleanos reais e duração numérica finita positiva. Datas usam AAAA-MM-DD, download não antecede criação. Caminhos são relativos à ficha (absolutos também aceitos). JSON duplicado, NaN e Infinity são recusados.

`ia.nivel`: `nenhuma`, `assistida` ou `gerada`. `componentes` é lista de textos: vazia somente para `nenhuma`. `descricao` explica as ações reais. A coerência estrutural é automatizada; contradições no significado do texto exigem pessoa. `procedencia.origem`: `propria`, `remix_proprio`, `remix_terceiro`, `dominio_publico`. `licenca.uso`: `comercial` ou `pessoal`. Os demais textos registram fatos e decisões do responsável. Documentos devem existir e ter bytes; seu conteúdo, autenticidade e suficiência não são validados.

| Automatizado | Revisão humana obrigatória |
|---|---|
| Campos, tipos, enumerações, datas e presença dos documentos | Veracidade editorial, identidade, créditos e autorizações |
| Coerência entre nível e componentes declarados | Significado da descrição de IA e ações efetivamente realizadas |
| Registro de plano; pendência Suno comercial sem plano de download pago ou com remix de terceiro | Interpretação dos termos, cadeia de direitos, exceções e licença aplicável |
| Estrutura RIFF, blocos, taxas, alinhamento e tamanho | Qualidade sonora, conteúdo, autoria e adequação técnica a cada destino |
| Duração por bytes com tolerância máxima de 0,1 s ou 1% | Aceitação final da plataforma e decisão de publicar |

WAV suportado: RIFF clássico, PCM inteiro, `fmt` de 16 bytes, mono/estéreo, 8/16/24/32 bits, 8–384 kHz. Extensible, RF64, float e comprimidos ficam fora do escopo; rejeição não significa arquivo universalmente inválido. Metadados exibidos são técnicos do cabeçalho, não tags editoriais. O programa verifica comprimentos sem ler as amostras; alteração de conteúdo que preserve estrutura pode passar. Não mede volume, não detecta IA, plágio ou direitos.

Em `destinos`, inclua apenas os destinos aplicáveis, com pelo menos uma entrada. Para Spotify por outra distribuidora, use só `spotify`. Para YouTube Studio, inclua `youtube_studio`. Se enviar via DistroKid, inclua `distrokid` também. Texto presente não significa ação realizada. Expressões comuns de pendência são recusadas, mas semântica não é certificada.

Códigos: **0** sem pendências automatizadas da ficha; **1** pendências de campos/documentos/WAV; **2** entrada JSON/arquivo de ficha ou uso da CLI inválido. Código 0 nunca implica aprovação da plataforma, interpretação de licença ou verificação real de direitos.

## Referências oficiais

A [tabela de políticas de 24/12/2026](docs/POLITICAS.md) reúne links oficiais Suno, Google, OpenAI, Spotify, YouTube e DistroKid. Foram consultadas páginas; geração e upload não foram testados.
