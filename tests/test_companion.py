import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bridge.companion import Project, Unavailable, ssh


class TestCompanion(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.db = Path(temp.name)/'fake.sqlite'
        self.con = sqlite3.connect(self.db)
        self.addCleanup(self.con.close)
        self.con.executescript("""
          CREATE TABLE orchestration_v2_projection_runtime_requests
            (runtime_request_id,thread_id,status,resolved_at,kind);
          CREATE TABLE orchestration_v2_projection_turn_items(thread_id,type,payload_json);
          INSERT INTO orchestration_v2_projection_runtime_requests VALUES ('q','t','pending',NULL,'user_input');
        """)
        self.payload = dict(requestId='q',questions=[dict(question='Which?',options=[dict(label='A')])])
        self.save()
        self.project = Project(temp.name, db=self.db)
        self.row = dict(threadId='t',latestRunId='r',status='running',title='example')

    def save(self):
        self.con.execute('DELETE FROM orchestration_v2_projection_turn_items')
        self.con.execute("INSERT INTO orchestration_v2_projection_turn_items VALUES ('t','user_input_request',?)",
                         (json.dumps(self.payload),))
        self.con.commit()

    @patch('bridge.companion.cli')
    def test_question(self, cli):
        cli.return_value=[self.row]
        card=self.project.cards()[0]
        self.assertEqual((card.phase,card.options),('等你回答',('A',)))
        with self.assertRaises(Unavailable): self.project.submit('A',card)
        self.project.write=True
        cli.side_effect=[[self.row],{'threadId':'t'}]
        self.assertIn('待核对', self.project.submit('A',card))
        cli.assert_called_with('send','t','-',message='A')

    @patch('bridge.companion.cli')
    def test_stale_multi_and_approval(self, cli):
        cli.return_value=[self.row]
        card=self.project.cards()[0]
        self.project.write=True
        self.payload['questions'].append(dict(question='Second?'))
        self.save()
        with self.assertRaises(Unavailable):self.project.submit('A',card)
        self.assertFalse(self.project.cards()[0].request)
        self.payload['questions'].pop()
        self.con.execute("UPDATE orchestration_v2_projection_runtime_requests SET kind='approval'")
        self.save()
        self.assertFalse(self.project.cards()[0].request)
        self.con.execute("UPDATE orchestration_v2_projection_runtime_requests SET status='resolved'")
        self.save()
        with self.assertRaises(Unavailable):self.project.submit('A',card)
        self.assertTrue(all(c.args[0]=='list' for c in cli.call_args_list))

    @patch('bridge.companion.cli')
    def test_results_and_start(self, cli):
        self.con.execute("UPDATE orchestration_v2_projection_runtime_requests SET status='resolved'")
        self.con.commit()
        self.row['status']='completed'
        cli.side_effect=[[self.row],dict(thread=self.row,messages=[
            dict(role='assistant',runId='previous',text='old'),
            dict(role='user',runId='r',text='goal'),
            dict(role='assistant',runId='r',text='**done**')]), {'threadId':'new'}]
        item=self.project.detail(self.project.cards()[0])
        self.assertEqual((item.phase,item.goal,item.update),('已完成','goal','done'))
        with self.assertRaises(Unavailable):self.project.submit('a task')
        self.project.write=True
        self.assertIn('新会话',self.project.submit('a task'))
        cli.assert_called_with('start',self.project.path,'-',message='a task')

    def test_host_key(self):
        self.assertIn('-oStrictHostKeyChecking=yes',ssh('user@board','echo'))
        with self.assertRaises(Unavailable):ssh('-oanything','echo')
