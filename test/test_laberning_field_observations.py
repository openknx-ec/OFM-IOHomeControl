import json
from pathlib import Path
import unittest


class LaberningFieldObservations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus = json.loads(
            (Path(__file__).parent / "corpus/laberning-field-observations-20261121.json").read_text()
        )

    def test_sunea_missing_final_reply_and_later_success_are_distinct(self):
        rows = self.corpus["sunea"]["frames"]
        commands = []
        for row in rows:
            data = bytes.fromhex(row.get("hex") or row["header_hex"])
            command = data[8]
            commands.append(command)
            self.assertEqual((data[0] & 31) + 1, row["length"])
            if command in (0x3C, 0x3D):
                self.assertNotIn("hex", row)
                self.assertEqual(len(data), 9)
                self.assertEqual(row["masked_bytes"], 6)
            else:
                self.assertEqual(len(data), row["length"])
        self.assertEqual(commands, [3, 0x3C, 0x3D, 3, 3, 0x3C, 0x3D, 3, 0x3C, 0x3D, 4])
        self.assertEqual(rows[-1]["line"], self.corpus["sunea"]["final_response_line"])

    def test_hekla_preserves_ack_and_command_observations_separately(self):
        frames = [bytes.fromhex(row["hex"]) for row in self.corpus["hekla"]["frames"]]
        self.assertEqual([data[8] for data in frames], [0x21, 0x21, 0x20, 0x20, 0x20, 0x20])
        self.assertEqual([data[13] for data in frames[:2]], [1, 0])
        self.assertEqual([int.from_bytes(data[13:], "little") for data in frames[2:]], [100, 1000, 2000, 10000])

    def test_restart_preserves_raw_decrease(self):
        values = [int.from_bytes(bytes.fromhex(raw), "big")
                  for raw in self.corpus["radiator_restart"]["values_hex"]]
        self.assertEqual(values, [3262, 3253])

    def test_resting_velux_log_preserves_lengths_sequences_and_repeat_headers(self):
        data=json.loads((Path(__file__).parent/'corpus/laberning-field-observations-20261130.json').read_text())
        self.assertFalse(data['replay_on_air'])
        report=next(r for r in data['reports'] if r['id']==7287954399)
        frames=[bytes.fromhex(r['hex']) for r in report['observations'] if 'hex' in r]
        for f in frames:
            self.assertEqual((f[0]&31)+1,len(f))
        first=next(f for f in frames if len(f)==23 and f[-8:-6]==bytes.fromhex('1A 8D'))
        second=next(f for f in frames if len(f)==25 and f[-8:-6]==bytes.fromhex('1A 8E'))
        self.assertEqual(first[2:5],bytes.fromhex('00 00 3F'))
        self.assertEqual(second[2:5],bytes.fromhex('00 00 7F'))
        self.assertEqual(second[11:17],bytes.fromhex('D4 00 80 C8 00 00'))
        stop=[f for f in frames if f[-8:-6]==bytes.fromhex('1A 90')]
        self.assertEqual({f[1] for f in stop},{0,0x20})
        self.assertEqual(len({f[9:] for f in stop}),1)
        # Repeated parser reports remain present; they are not RF timing evidence.
        self.assertGreater(len(frames),len(set(frames)))

    def test_field_archive_masks_authentication_and_keeps_source_boundaries(self):
        data=json.loads((Path(__file__).parent/'corpus/laberning-field-observations-20261130.json').read_text())
        self.assertEqual(len(data['reports']),5)
        for report in data['reports']:
            self.assertEqual(len(report['body_sha256']),64)
            self.assertIn('#issuecomment-',report['source_url'])
            for row in report['observations']:
                if 'header_hex' in row:
                    header=bytes.fromhex(row['header_hex'])
                    self.assertEqual(len(header)+row['masked_bytes'],row['length'])
                    if header[8] in (0x3c,0x3d): self.assertNotIn('hex',row)


if __name__ == "__main__":
    unittest.main()
