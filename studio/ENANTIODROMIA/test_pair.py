import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import numpy as np
import pair
from pair import audio, SR, N, score, synth, alpha, vowel, CFG


class TestPilot(unittest.TestCase):
    def test_mirror(self):
        for t in np.linspace(0,60,500):
            self.assertAlmostEqual(alpha(t,True)+alpha(t,False),1)
        self.assertEqual((alpha(0,True),alpha(60,True)),(0,1))

    def test_notes(self):
        for name in CFG['tracks']:
            data = score(name,None,'test')
            src = vowel(140,SR)
            for e in data['events']:
                self.assertLessEqual(e['sample']+round(e['duration']*SR),N)
                self.assertAlmostEqual(e['seconds']*SR,e['sample'])
            for voice in pair.VOICES:
                e = next(i for i in data['events'] if i['instrument']==voice)
                y = synth(e,src)
                self.assertTrue(np.isfinite(y).all() and audio.rms(y)>0)
                np.testing.assert_array_equal(y,synth(e,src))
                self.assertLess(np.max(abs(y[[0,-1]])),1e-6)

    def test_pipeline(self):
        # Ephemeral metronome fixtures, never published as artist recordings.
        with tempfile.TemporaryDirectory(dir=pair.ROOT/'exports') as folder:
            root = Path(folder)
            paths = {}
            for name,c in CFG['tracks'].items():
                t = np.arange(SR*64)/SR
                a = t%(60/c['study_bpm'])
                x = .4*np.sin(2*np.pi*65*a)*np.exp(-22*a)+.07*np.sin(2*np.pi*220*t)
                path = root/(name+'.wav')
                audio.save(path,np.column_stack([x,x]))
                paths[name+'_V4_A'] = path
            out = root/'trial'
            with patch.object(pair,'select',paths.get):
                pair.run(out,True)
            for name,c in CFG['tracks'].items():
                data = pair.json.loads((out/(name+'_analysis.json')).read_text())
                self.assertAlmostEqual(data['bpm'],c['study_bpm'],delta=.09)
                self.assertGreater(len(data['short_lufs_3s_ending_at_3s_then_every_second']),55)
                raw = audio.decode(out/(name+'_raw.wav'),length=61)
                ref = audio.decode(paths[name+'_V4_A'],length=65)
                i = round(data['start']*SR)
                np.testing.assert_array_equal(raw,ref[i:i+N])
            stats = pair.json.loads((out/'manifest.json').read_text())['measurements']
            self.assertEqual(len(stats),6)
            self.assertLess(np.ptp([v['lufs'] for v in stats.values()]),.5)


if __name__=='__main__':
    unittest.main()
