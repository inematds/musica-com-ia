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
