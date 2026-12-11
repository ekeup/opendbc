import re
import unittest
from types import SimpleNamespace

from opendbc.can import CANPacker, CANParser
from opendbc.car.honda import hondacan
from opendbc.car.honda.fingerprints import FW_VERSIONS
from opendbc.car.honda.values import CAR, HONDA_BOSCH, HONDA_BOSCH_TJA_CONTROL

HONDA_FW_VERSION_RE = br"[A-Z0-9]{5}(-|,)[A-Z0-9]{3}(-|,)[A-Z0-9]{4}(\x00){2}$"


class TestHondaFingerprint(unittest.TestCase):
  def test_fw_version_format(self):
    # Asserts all FW versions follow an expected format
    for fw_by_ecu in FW_VERSIONS.values():
      for fws in fw_by_ecu.values():
        for fw in fws:
          assert re.match(HONDA_FW_VERSION_RE, fw) is not None, fw

  def test_tja_bosch_only(self):
    assert set(HONDA_BOSCH_TJA_CONTROL).issubset(set(HONDA_BOSCH)), "Nidec car found in TJA control list"


class TestHondaHudDistance(unittest.TestCase):
  def test_four_bars_encode_as_zero(self):
    dbc = "honda_crv_touring_2016_can_generated"
    packer, parser = CANPacker(dbc), CANParser(dbc, [("ACC_HUD", 0)], 0)
    cp = SimpleNamespace(carFingerprint=CAR.HONDA_CRV, flags=0)
    acc_hud = {k: 0 for k in ("FCM_OFF", "FCM_OFF_2", "FCM_PROBLEM", "ICONS")}
    for bars, wire in ((1, 1), (2, 2), (3, 3), (4, 0)):
      hud = SimpleNamespace(leadDistanceBars=bars, leadVisible=True)
      msg = hondacan.create_acc_hud(packer, 0, cp, True, 0, 0, hud, 0, False, acc_hud, 1)
      parser.update([0, [msg]])
      assert parser.vl["ACC_HUD"]["HUD_DISTANCE"] == wire
