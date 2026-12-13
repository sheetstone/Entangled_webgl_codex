import unittest
import numpy as np
from pilot import CONFIG, RATE, euclidean, metal, score


class ScoreTests(unittest.TestCase):
    def test_balanced_cyclic_gaps_and_rotation(self):
        for n in range(2,25):
            for k in range(1,n+1):
                pulses = euclidean(k,n)
                slots = [i for i,v in enumerate(pulses) if v]
                self.assertEqual(len(slots),k)
                self.assertEqual(euclidean(k,n,3),[pulses[(i-3)%n] for i in range(n)])
                gaps = np.diff(slots+[n+slots[0]])
                self.assertLessEqual(max(gaps)-min(gaps),1)

    def test_exact_grid_and_seed(self):
        a=score()
        self.assertEqual(a,score())
        self.assertEqual(len(a["events"]),128)
        counts=[0,0]
        for e in a["events"]:
            expected=round((4*e["cycle"]+e["step"]/2)*60/CONFIG["bpm"]*RATE)
            self.assertEqual(e["sample"],expected)
            self.assertEqual(e["time"],expected/RATE)
            counts[e["voice_index"]]+=1
        self.assertEqual(counts,[48,80])

    def test_synth_fade_and_bandlimit(self):
        for v in range(2):
            event=next(e for e in score()["events"] if e["voice_index"]==v)
            voice=CONFIG["voices"][v]
            self.assertLess(max(voice["partials_hz"]),RATE/2)
            hit=metal(event,voice)
            self.assertTrue(np.isfinite(hit).all())
            self.assertEqual(hit[0].tolist(),[0,0])
            self.assertEqual(hit[-1].tolist(),[0,0])


if __name__=="__main__":
    unittest.main()
