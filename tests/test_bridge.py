import sqlite3, tempfile, unittest, wave
from pathlib import Path
from bridge.t3_pebble import read,Summary

class TestBridge(unittest.TestCase):
    def test_status_only(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/"fixture.sqlite"
            con=sqlite3.connect(db)
            con.executescript("""
            CREATE TABLE orchestration_v2_projection_threads(thread_id,archived_at,deleted_at);
            CREATE TABLE orchestration_v2_projection_runs(thread_id,status,completed_at);
            CREATE TABLE orchestration_v2_projection_runtime_requests(thread_id,runtime_request_id,kind,status,resolved_at);
            INSERT INTO orchestration_v2_projection_threads VALUES ('aa',NULL,NULL),('bb',NULL,NULL),('archived',1,NULL),('deleted',NULL,1);
            INSERT INTO orchestration_v2_projection_runs VALUES ('aa','running',NULL),('aa','running',NULL),('bb','waiting',NULL),('archived','running',NULL),('deleted','running',NULL);
            INSERT INTO orchestration_v2_projection_runtime_requests VALUES ('aa','a','approval','pending',NULL),('bb','b','user_input','pending',NULL),('aa','z','user_input','resolved',1),('deleted','c','user_input','pending',NULL);
            """)
            con.close()
            self.assertEqual(read(db),({'aa','bb'},{('bb','b')}))
            s=Summary(); packed,fresh=s.update(*read(db))
            self.assertTrue(fresh); self.assertEqual(packed[:6],b'T3P1\x01\x01')
            self.assertEqual(len(packed),42)
            self.assertEqual(s.update(*read(db)),(packed,False))
            self.assertTrue(s.update({'aa','bb'},{('bb','c')})[1])
            self.assertFalse(s.update({'aa','bb'},set())[1])
    def test_limit(self):
        s=Summary();w,_=s.update(set(range(400)),{(9,'ask')})
        self.assertEqual(len(w),42); self.assertEqual(w[4:6],bytes([255,1]))
        self.assertTrue(w[10]&128)
    def test_wav(self):
        with wave.open('output/bin/notify.wav') as w:
            self.assertEqual((w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes()),(1,2,16000,8000))
