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
