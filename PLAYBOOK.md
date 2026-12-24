# Do Assobio ao Lançamento — construir da pasta vazia

Você construirá um checador local de ficha e WAV, executado manualmente, sem geração ou publicação.

```mermaid
flowchart LR
 F[Ficha JSON] --> V[Validação de campos]
 W[WAV somente leitura] --> R[Inspeção RIFF]
 V --> P[Pendências e metadados]
 R --> P
 P --> H[Revisão humana obrigatória]
```

## Antes de começar

Python 3.10+, terminal e editor UTF-8. Sem pacotes externos ou custo de API. Testado em Linux com Python 3; confira sua versão. Serviços externos não fazem parte da execução.

## Árvore final

```text
checar.py                 # CLI e validações
exemplos/ficha.json        # demonstração pendente
tests/test_checar.py       # testes com silêncio temporário
docs/POLITICAS.md          # consulta oficial e roteiro
README.md                 # operação e limites
PLAYBOOK.md               # este manual
```

## 1. Preparar — 🧠 você

Em uma pasta vazia:

```bash
mkdir -p exemplos tests docs
python3 --version
```

Conferência: versão 3.10 ou superior. Copie cada bloco abaixo integralmente para o caminho indicado, preservando UTF-8. O próprio PLAYBOOK pode ser salvo como PLAYBOOK.md. Nenhum arquivo depende de download ou de outro repositório.

## 2. Implementar — 🧠 você ou 🤖 assistente

Prompt copiável: “Crie os arquivos abaixo exatamente como especificados. Use somente Python stdlib. Não gere áudio fora dos testes de silêncio, não use rede e não publique. Execute a verificação da etapa 3.”

### Arquivo `checar.py`

````python
"""Do Assobio ao Lançamento: inspeção local, somente leitura."""
import argparse
import datetime
import json
import math
from pathlib import Path
import struct
import sys

AVISO = 'Sem pendências automatizadas não significa aprovação, licença válida ou direitos verificados.'
HUMANA = ['Conferir autenticidade e alcance dos documentos e direitos de todos os insumos.',
          'Conferir descrição livre de IA, vozes, identidade, créditos, capa e conteúdo explícito.',
          'Revisar licença conforme plano, criação, download e origem de remixes.',
          'Confirmar regras e especificações atuais com a distribuidora e o destino.']


def wav_info(path):
    """Valida estrutura RIFF PCM clássica sem interpretar ou reproduzir amostras."""
    with Path(path).open('rb') as f:
        size = f.seek(0, 2)
        f.seek(0)
        head = f.read(12)
        if len(head) != 12 or head[:4] != b'RIFF' or head[8:] != b'WAVE':
            raise ValueError('Esperado WAV RIFF PCM clássico.')
        if struct.unpack('<I', head[4:8])[0] + 8 != size:
            raise ValueError('Tamanho RIFF inconsistente ou arquivo truncado.')
        fmt = None
        data = None
        while f.tell() < size:
            h = f.read(8)
            if len(h) != 8:
                raise ValueError('Cabeçalho de bloco truncado.')
            tag, n = struct.unpack('<4sI', h)
            if f.tell() + n + n % 2 > size:
                raise ValueError('Bloco truncado.')
            if tag == b'fmt ':
                if fmt is not None or n != 16:
                    raise ValueError('Formato duplicado ou variante não suportada.')
                fmt = struct.unpack('<HHIIHH', f.read(n))
            else:
                if tag == b'data':
                    if data is not None:
                        raise ValueError('Bloco data duplicado.')
                    data = n
                f.seek(n, 1)
            f.seek(n % 2, 1)
        if fmt is None or data is None:
            raise ValueError('Falta fmt ou data.')
        codec, canais, taxa, byte_rate, alinhamento, bits = fmt
        if codec != 1 or canais not in (1, 2) or bits not in (8, 16, 24, 32) or not 8000 <= taxa <= 384000:
            raise ValueError('PCM fora do escopo: mono/estéreo, 8–32 bits, 8–384 kHz.')
        if alinhamento != canais * bits // 8 or byte_rate != taxa * alinhamento:
            raise ValueError('Taxas ou alinhamento incoerentes.')
        if not data or data % alinhamento:
            raise ValueError('Dados vazios ou quadro incompleto.')
        return dict(canais=canais, taxa_hz=taxa, bits=bits, quadros=data // alinhamento,
                    duracao_s=data / byte_rate)


def texto(v):
    return isinstance(v, str) and bool(v.strip())


def validar(d, base):
    erros = []
    def exigir(ok, msg):
        if not ok:
            erros.append(msg)
    if not isinstance(d, dict):
        return ['A ficha deve ser objeto JSON.'], None
    campos = {'versao', 'demonstrativo', 'titulo', 'artista', 'creditos', 'idioma', 'explicito',
              'wav', 'duracao_s', 'ia', 'procedencia', 'licenca', 'destinos'}
    exigir(set(d) == campos, 'Campos da raiz ausentes ou desconhecidos; use o manifesto modelo.')
    exigir(type(d.get('versao')) is int and d['versao'] == 1, 'versao deve ser 1 inteiro.')
    exigir(type(d.get('demonstrativo')) is bool, 'demonstrativo deve ser booleano.')
    exigir(d.get('demonstrativo') is False, 'Manifesto demonstrativo não habilita status sem pendências.')
    for k in ('titulo', 'artista', 'creditos', 'idioma', 'wav'):
        exigir(texto(d.get(k)), k + ': texto não vazio obrigatório.')
    exigir(type(d.get('explicito')) is bool, 'explicito deve ser booleano.')
    dur = d.get('duracao_s')
    dur_ok = type(dur) in (int, float) and 0 < dur <= 1e12 and math.isfinite(dur)
    exigir(dur_ok, 'duracao_s deve ser número finito positivo.')
    def objeto(key, keys):
        obj = d.get(key)
        if not isinstance(obj, dict):
            erros.append(key + ': objeto obrigatório.')
            return {}
        exigir(set(obj) == set(keys), key + ': campos ausentes ou desconhecidos.')
        return obj
    ia = objeto('ia', ('nivel', 'descricao', 'componentes'))
    exigir(ia.get('nivel') in ('nenhuma', 'assistida', 'gerada'), 'ia.nivel inválido.')
    exigir(texto(ia.get('descricao')), 'ia.descricao obrigatória; significado exige revisão humana.')
    comp = ia.get('componentes')
    valid_comp = isinstance(comp, list) and all(texto(x) for x in comp)
    exigir(valid_comp, 'ia.componentes deve ser lista de textos.')
    if valid_comp:
        exigir((not comp) if ia.get('nivel') == 'nenhuma' else bool(comp), 'Nível de IA incoerente com componentes declarados.')
    proc = objeto('procedencia', ('origem', 'insumos', 'evidencias'))
    exigir(proc.get('origem') in ('propria', 'remix_proprio', 'remix_terceiro', 'dominio_publico'), 'procedencia.origem inválida.')
    exigir(texto(proc.get('insumos')), 'Descreva procedência de todos os insumos.')
    lic = objeto('licenca', ('servico', 'plano_criacao', 'plano_download', 'criacao', 'download', 'uso', 'evidencias'))
    for k in ('servico', 'plano_criacao', 'plano_download'):
        exigir(texto(lic.get(k)), 'licenca.' + k + ' obrigatório.')
    exigir(lic.get('uso') in ('comercial', 'pessoal'), 'licenca.uso inválido.')
    datas = []
    for k in ('criacao', 'download'):
        try:
            v = lic.get(k)
            if not isinstance(v, str) or len(v) != 10:
                raise ValueError()
            datas.append(datetime.date.fromisoformat(v))
        except ValueError:
            erros.append('licenca.' + k + ': data ISO AAAA-MM-DD obrigatória.')
    if len(datas) == 2:
        exigir(datas[0] <= datas[1], 'Download anterior à criação.')
    for obj, nome in ((proc, 'procedencia'), (lic, 'licenca')):
        ev = obj.get('evidencias')
        exigir(isinstance(ev, list) and bool(ev) and all(texto(x) for x in ev), nome + ': lista de documentos locais obrigatória.')
        if isinstance(ev, list):
            for p in ev:
                if texto(p):
                    try:
                        arquivo = base / p
                        exigir(arquivo.is_file() and arquivo.stat().st_size > 0, nome + ': documento ausente/vazio: ' + p)
                    except OSError:
                        erros.append(nome + ': documento inacessível.')
    if str(lic.get('servico', '')).strip().casefold() == 'suno' and lic.get('uso') == 'comercial':
        exigir(str(lic.get('plano_download', '')).strip().casefold() in ('pro', 'premier'), 'Suno comercial: registre download em plano pago e seu comprovante.')
        exigir(proc.get('origem') != 'remix_terceiro', 'Suno: remix de outro criador não elegível para uso comercial.')
    campos_por_destino = {
        'spotify': ('distribuidora', 'registro_ia'),
        'youtube_studio': ('declaracao_ia',),
        'distrokid': ('direitos', 'sem_imitacao', 'sem_spam'),
    }
    dest = d.get('destinos')
    if not isinstance(dest, dict):
        dest = {}
    exigir(bool(dest) and dest.keys() <= campos_por_destino.keys(),
           'destinos: inclua pelo menos um destino reconhecido e remova os demais.')
    for k, fields in campos_por_destino.items():
        if k not in dest:
            continue
        sub = dest[k]
        keys = set(fields)
        exigir(isinstance(sub, dict) and set(sub) == keys, 'destinos.' + k + ': estrutura inválida.')
        if isinstance(sub, dict):
            for key in keys:
                exigir(texto(sub.get(key)) and not any(t in str(sub.get(key)).casefold() for t in ('a confirmar', 'a revisar', 'pendente', 'preencher')), k + '.' + key + ': registre revisão/encaminhamento; não é aprovação.')
    meta = None
    if texto(d.get('wav')):
        try:
            meta = wav_info(base / d['wav'])
            if dur_ok:
                exigir(abs(meta['duracao_s'] - dur) <= max(0.1, dur * .01), 'Duração difere mais de 0,1 s ou 1%.')
        except (OSError, ValueError, struct.error) as e:
            erros.append('WAV: ' + str(e))
    return erros, meta


def pares(items):
    out = {}
    for k, v in items:
        if k in out:
            raise ValueError('Chave JSON duplicada: ' + k)
        out[k] = v
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, usage='%(prog)s ficha.json')
    p.add_argument('ficha', help='caminho da ficha JSON UTF-8')
    args = p.parse_args(argv)
    try:
        path = Path(args.ficha)
        if path.stat().st_size > 1024 * 1024:
            raise ValueError('Ficha excede 1 MiB.')
        d = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=pares,
                       parse_constant=lambda x: (_ for _ in ()).throw(ValueError('Número JSON inválido: ' + x)))
        erros, meta = validar(d, path.resolve().parent)
    except (OSError, ValueError, RecursionError) as e:
        print('ERRO DE ENTRADA:', e, file=sys.stderr)
        return 2
    print('PENDÊNCIAS DA FICHA' if erros else 'SEM PENDÊNCIAS AUTOMATIZADAS DA FICHA')
    for e in erros:
        print('- ' + e)
    if meta:
        print('Cabeçalho PCM:', json.dumps(meta, ensure_ascii=False))
    print('REVISÃO HUMANA OBRIGATÓRIA')
    for item in HUMANA:
        print('- ' + item)
    print(AVISO)
    return 1 if erros else 0

if __name__ == '__main__':
    sys.exit(main())

````

### Arquivo `exemplos/ficha.json`

````json
{
  "versao": 1,
  "demonstrativo": true,
  "titulo": "Exemplo fictício — não distribuir",
  "artista": "Artista fictício",
  "creditos": "Preencher compositores, intérpretes e produtores reais",
  "idioma": "pt",
  "explicito": false,
  "wav": "minha-faixa.wav",
  "duracao_s": 180,
  "ia": {"nivel": "assistida", "descricao": "Exemplo: assistência editorial declarada pelo responsável", "componentes": ["texto editorial"]},
  "procedencia": {"origem": "propria", "insumos": "Descrever gravações, letras, vozes e amostras", "evidencias": ["documentos/procedencia.txt"]},
  "licenca": {"servico": "Suno", "plano_criacao": "Pro", "plano_download": "Pro", "criacao": "2026-12-20", "download": "2026-12-21", "uso": "comercial", "evidencias": ["documentos/licenca.txt"]},
  "destinos": {
    "spotify": {"distribuidora": "A confirmar", "registro_ia": "A confirmar no fluxo da distribuidora"},
    "youtube_studio": {"declaracao_ia": "A revisar conforme foco e conteúdo do vídeo"},
    "distrokid": {"direitos": "A revisar", "sem_imitacao": "A revisar", "sem_spam": "A revisar"}
  }
}

````

### Arquivo `tests/test_checar.py`

````python
import copy
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from checar import validar, wav_info

class ChecadorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.wav = self.base / 'silencio.wav'
        with wave.open(str(self.wav), 'wb') as w:
            w.setparams((1, 2, 8000, 0, 'NONE', 'not compressed'))
            w.writeframes(b'\0' * 16000)
        (self.base / 'doc.txt').write_text('Documento fictício de teste; não prova direitos.')
        self.d = json.loads((Path(__file__).resolve().parents[1] / 'exemplos/ficha.json').read_text())
        self.d.update(demonstrativo=False, wav='silencio.wav', duracao_s=1)
        for k in ('procedencia', 'licenca'):
            self.d[k]['evidencias'] = ['doc.txt']
        self.d['destinos'] = {'spotify': {'distribuidora': 'Exemplo', 'registro_ia': 'Revisado pelo responsável'}, 'youtube_studio': {'declaracao_ia': 'Revisado pelo responsável'}, 'distrokid': {'direitos': 'Revisado pelo responsável', 'sem_imitacao': 'Revisado pelo responsável', 'sem_spam': 'Revisado pelo responsável'}}
    def test_base(self):
        self.assertEqual(validar(self.d, self.base)[0], [])
        self.assertEqual(wav_info(self.wav)['duracao_s'], 1)
    def test_extremos(self):
        self.d['duracao_s'] = 10 ** 400
        self.assertTrue(validar(self.d, self.base)[0])
        self.d['duracao_s'] = 1
        self.d['licenca'].update(servico='Suno ', plano_download='Free')
        self.assertTrue(validar(self.d, self.base)[0])
    def test_tipos(self):
        for k in self.d:
            with self.subTest(k=k):
                d = copy.deepcopy(self.d); d[k] = None
                self.assertTrue(validar(d, self.base)[0])
    def test_booleano_nao_numero(self):
        self.d['duracao_s'] = True
        self.assertTrue(validar(self.d, self.base)[0])
    def test_coerencia(self):
        self.d['ia']['nivel'] = 'nenhuma'
        self.assertTrue(validar(self.d, self.base)[0])
    def test_documento_ausente(self):
        self.d['licenca']['evidencias'] = ['inexistente']
        self.assertTrue(validar(self.d, self.base)[0])
    def test_plano_e_remix(self):
        for campo, valor in [('plano_download', 'Free'), ('download', '2020-01-01')]:
            d = copy.deepcopy(self.d); d['licenca'][campo] = valor
            self.assertTrue(validar(d, self.base)[0])
        self.d['procedencia']['origem'] = 'remix_terceiro'
        self.assertTrue(validar(self.d, self.base)[0])
    def test_duracao(self):
        self.d['duracao_s'] = 2
        self.assertTrue(validar(self.d, self.base)[0])
    def test_truncado(self):
        self.wav.write_bytes(self.wav.read_bytes()[:-1])
        with self.assertRaises(ValueError): wav_info(self.wav)
    def test_alinhamento(self):
        b = bytearray(self.wav.read_bytes()); b[32:34] = struct.pack('<H', 7)
        self.wav.write_bytes(b)
        with self.assertRaises(ValueError): wav_info(self.wav)
    def test_destinos_opcionais(self):
        spotify = self.d['destinos']['spotify']
        self.d['destinos'] = {'spotify': spotify}
        self.assertEqual(validar(self.d, self.base)[0], [])
        for invalido in ({}, [], {'outro': {}}, {'spotify': None}):
            with self.subTest(destinos=invalido):
                self.d['destinos'] = invalido
                self.assertTrue(validar(self.d, self.base)[0])

    def test_cli(self):
        script = str(Path(__file__).resolve().parents[1] / 'checar.py')
        for payload, code in [(json.dumps(self.d), 0), ('{}', 1), ('{"a":1,"a":2}', 2), ('NaN', 2), ('{', 2)]:
            (self.base / 'f.json').write_text(payload)
            r = subprocess.run([sys.executable, script, str(self.base / 'f.json')], capture_output=True, text=True)
            self.assertEqual(r.returncode, code, r.stderr)
    def test_somente_leitura(self):
        before = self.wav.read_bytes()
        validar(self.d, self.base)
        self.assertEqual(before, self.wav.read_bytes())

if __name__ == '__main__': unittest.main()

````

### Arquivo `docs/POLITICAS.md`

````markdown
# Políticas e páginas oficiais — 24/12/2026

Consulta documental; não houve geração, conexão de contas ou upload. Reconfira os termos no momento de cada operação. Disponibilidade e elegibilidade variam por conta e região.

| Serviço | Regra e implicação para a ficha | Fonte oficial |
|---|---|---|
| Suno: criação e download | Registre plano e data de ambos. Criar, ouvir e compartilhar na biblioteca não equivale a download nem uso comercial. O anúncio distingue contas gratuitas abertas antes de 03/09/2026, elegíveis a até sete downloads de teste vitalícios, das abertas a partir dessa data, que podem receber testes ocasionais. Consulte a conta para saber sua cota atual. Downloads pagos e termos aplicáveis condicionam uso comercial. | [Downloads](https://suno.com/blog/suno-updates-tos), [Termos](https://suno.com/terms) |
| Suno: licença | Uso básico é pessoal/não comercial. Preserve comprovante do download autorizado, plano e termos aplicáveis. Contrato de uso não resolve direitos de insumos nem garante proteção autoral do resultado. O kit não interpreta o contrato. | [Termos](https://suno.com/terms) |
| Suno: remixes | Remix próprio pode ser elegível com assinatura/download pago, inclusive se original nasceu fora da assinatura. Remix de outro criador não é elegível para uso comercial; permissão para remixar não concede comercialização. Obras de domínio público disponibilizadas pelo Suno têm condições próprias de download pago. | [Remixes, atualizado 02/12/2026](https://help.suno.com/en/articles/9604993) |
| Lyria 4 | Entrada de áudio e melodia vocalizada, edição por seções e instrumentos no Flow Music; prévia no Gemini para Google AI Ultra elegível. Anúncio de capacidade não é licença comercial universal. Registre produto, plano, termos e permissões aplicáveis ao download efetivo. | [Google](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/lyria-4/) |
| Astra | Compreensão de áudio/vídeo anunciada com disponibilidade gradual. Neste roteiro, somente análise pelo chat da assinatura. Não constitui perícia de direitos ou integração com geradores. | [OpenAI](https://openai.com/index/introducing-gpt-6-3-astra/) |
| Spotify via distribuidora | Rever direitos, identidade, ausência de imitação vocal não autorizada, spam e manipulação. Informação de IA chega por parceiros; não presumir campo universal. Créditos de IA e selo de identidade artística sintética são processos distintos. | [Proteções](https://newsroom.spotify.com/2025-09-25/spotify-strengthens-ai-protections/), [Atualização](https://newsroom.spotify.com/2026-10-20/prioritizing-human-artistry/), [Identidade](https://newsroom.spotify.com/2026-08-11/ai-persona-badges-transparency/) |
| YouTube Studio | Declarar IA quando música criada por IA é foco principal do vídeo; também revisar outras alterações realistas relevantes. Registrar a decisão e preencher o campo do Studio no envio futuro. Não basta mencionar na descrição. | [Ajuda do YouTube](https://support.google.com/youtube/answer/14328491) |
| DistroKid | Exige todos os direitos necessários, inclusive insumos; proíbe imitação não autorizada, spam em massa e infração. Destinos podem rejeitar/remover. Confirmar formatos e procedimento de declaração no fluxo vigente. | [Ajuda DistroKid](https://support.distrokid.com/hc/en-us/articles/41182362733715-Can-I-Upload-Music-Made-With-AI-Tools-to-DistroKid) |

## Passo a passo documental pelas páginas oficiais

1. Abra os termos do Suno e o artigo de downloads. Identifique o plano e registre as datas relevantes da sua faixa existente. No site Suno, confira a conta, o histórico e as condições aplicáveis à versão. Para remix, leia o artigo específico antes de decidir a finalidade.
2. Abra o anúncio oficial do Lyria 4. Siga os links oficiais para Flow Music ou Gemini e verifique elegibilidade antes de planejar uso futuro. Guarde a documentação do produto efetivamente usado. Não transfira termos de outro produto Google. Este kit não solicita geração ou envio de áudio.
3. Para análise opcional, abra ChatGPT pela assinatura e confira se Astra está disponível. Cole a ficha sem dados privados. Peça: “Liste lacunas editoriais e contradições; não gere áudio, não reproduza música e não conclua direitos ou licença.” A análise textual não certifica a faixa.
4. Separe seus documentos locais: origem de letras, gravações e amostras; autorizações de vozes e identidade; plano, criação, download e termos. Preencha o manifesto com caminhos relativos a ele.
5. Consulte as políticas dos três destinos na tabela. Registre quem revisou e como a declaração será feita. Para Spotify, identifique a distribuidora e confirme com ela o envio de informações de IA. Para YouTube, revise também o vídeo. Para DistroKid, examine direitos, imitação e spam separadamente.
6. Rode o checador local. Resolva pendências e faça a revisão humana. Qualquer envio futuro é uma etapa externa independente, não executada ou aprovada pelo kit.

### Onde registrar as etapas em cada site

- **Suno.** Abra a tela Create e confira a versão no seletor do modelo. A família v6 oferece variantes com controles e perfis diferentes no seletor, e recursos como prolongar a faixa ou carregar uma gravação dependem do modo e plano. Se partir de áudio próprio autorizado, a opção **Audio Upload** usa a gravação como ponto de partida. Escolha se pretende estender a ideia (Extend) e confira a versão resultante na Library. Registre a versão que for usar, escolha o download oferecido pelo próprio site e arquive o comprovante desse download. Consulte termos específicos para remixes. [Modelos Suno](https://help.suno.com/en/articles/13924737) · [Entrada de áudio](https://help.suno.com/en/articles/6141569)
- **Lyria 4.** Abra o **Flow Music** pelo anúncio oficial. Importe sua gravação autorizada quando o recurso estiver disponível. Organize as seções do projeto, escolha a seção ou o instrumento a revisar e ouça a revisão no próprio editor. Exporte o resultado pelo produto ou para o seu editor de áudio e identifique a versão. Se você usou uma gravação ou uma seção editada, anote a origem e o que mudou quando salvar a versão. Na prévia do Gemini, confira se os controles de áudio estão disponíveis para sua conta e região. [Google DeepMind](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/lyria-4/)
- **GPT-6.3 Astra.** No ChatGPT pela assinatura, confirme se a conta permite anexar áudio. Com um arquivo próprio autorizado para esse uso, você pode pedir observações sobre transições entre seções ou uma lista de pontos para revisar na sua própria escuta. A ficha continua sendo preenchida com o que você sabe sobre a produção, sem inferir origem ou autorização pelo som. [OpenAI](https://openai.com/index/introducing-gpt-6-3-astra/)

### Exemplo de destino único

Para Spotify via uma distribuidora diferente do DistroKid, conserve só `spotify` dentro de `destinos`. Exemplo fictício:

```json
{"spotify":{"distribuidora":"Distribuidora Exemplo","registro_ia":"Informação sobre voz e arranjo preparada para a distribuidora em 24/12/2026"}}
```

Uma distribuidora entrega a gravação e seus dados a serviços como o Spotify. Confirme quais informações de IA ela recebe e repassa. Ao enviar pelo YouTube Studio, conserve também `youtube_studio`. Use `distrokid` quando essa for a distribuidora.

````

### Arquivo `README.md`

````markdown
# Do Assobio ao Lançamento

[Português](README.md) · [English](README.en.md) · [Español](README.es.md)

![Do Assobio ao Lançamento](guia/assets/banner.jpg)

[Guia](https://inematds.github.io/musica-com-ia/guia/) · 🎬 Vídeo: em preparação.

Você fez a faixa. Quais documentos e declarações ainda faltam?

[Construir do zero: PLAYBOOK](PLAYBOOK.md) · [Políticas e roteiro oficial](docs/POLITICAS.md)

## Para que serve este kit

Conferir localmente uma ficha JSON e a estrutura do WAV PCM fornecido por você. Python 3.10+ e biblioteca padrão, sem dependências, rede, credenciais ou reprodução de áudio.

## Passo para uma IA

“Leia README, PLAYBOOK e checar.py. Execute os testes locais. Revise minha ficha como texto, indique lacunas e separe fatos declarados de evidências verificadas. Não gere, toque, modifique ou reproduza áudio; não conecte serviços, use APIs ou publique. Não conclua direitos.”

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

````

## 3. Verificar — ⚙️ Python, 🧠 você interpreta

```bash
python3 -m unittest discover -s tests -v
python3 checar.py exemplos/ficha.json
```

Primeiro: 13 testes e OK, código 0. Segundo: PENDÊNCIAS DA FICHA, código 1; exemplo fictício, WAV e documentos ausentes. A suíte cobre também códigos 0 e 2, truncamento, tipos, datas, plano e leitura sem alteração.

## 4. Usar — 🧠 você

```bash
cp exemplos/ficha.json minha-ficha.json
python3 checar.py minha-ficha.json
```

Edite a cópia antes do segundo comando com dados reais e arquivos existentes. Conferência: leia as pendências e a revisão humana, mesmo se o código for 0. Nenhum comando produz uma faixa.

## Agendamento e monitoramento

Execução manual, sem timer ou processo persistente. O relatório vai ao terminal; código de saída informa o resultado. Ctrl+C interrompe. Não há logs automáticos nem conexão externa.

## Quando der errado

Código 2: confira caminho, JSON UTF-8, chaves duplicadas e limite de 1 MiB. Código 1: corrija os itens listados. WAV fora do escopo requer inspeção por ferramenta apropriada; este kit não converte arquivos. Documento existente continua sujeito à revisão humana.

## Próximos passos

Amplie formatos apenas com casos de teste e regras explícitas. Atualize políticas por fontes oficiais. Preserve a separação entre conferência estrutural e decisões de direitos. O roteiro de aprendizagem está no README; páginas e publicação ficam fora deste kit.
