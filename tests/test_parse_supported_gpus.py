import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


class TestParseSupportedGpus(unittest.TestCase):
    def test_idempotent_provides(self):
        json_content = '''{
  "chips": [
    {"devid": "0x1234", "name": "GPU A"},
    {"devid": "0x1234", "name": "GPU A Duplicate"},
    {"devid": "0x5678", "name": "GPU B"}
  ]
}'''
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
<component type="driver">
  <id>com.nvidia.driver</id>
  <provides>
    <modalias>pci:v000010DEd00001234sv*sd*bc*sc*i*</modalias>
    <modalias>pci:v000010DEd0000DEADsv*sd*bc*sc*i*</modalias>
    <binary>nvidia-driver</binary>
  </provides>
</component>
'''
        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = os.path.join(tmpdir, 'supported-gpus.json')
            xml_path = os.path.join(tmpdir, 'com.nvidia.driver.metainfo.xml')
            with open(json_path, 'w') as f:
                f.write(json_content)
            with open(xml_path, 'w') as f:
                f.write(xml_content)

            script = os.path.join(
                os.path.dirname(__file__), '..', 'parse-supported-gpus.py'
            )
            for _ in range(2):
                result = subprocess.run(
                    [sys.executable, script, json_path, xml_path],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr)

            tree = ET.parse(xml_path)
            root = tree.getroot()
            provides = root.find('provides')
            self.assertIsNotNone(provides)
            modaliases = [m.text for m in provides.findall('modalias')]
            self.assertEqual(len(modaliases), 2)
            self.assertIn('pci:v000010DEd00001234sv*sd*bc*sc*i*', modaliases)
            self.assertIn('pci:v000010DEd00005678sv*sd*bc*sc*i*', modaliases)
