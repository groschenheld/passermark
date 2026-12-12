# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Reading the Windows driver's PPD for the log: the ticket lines are found (sample: the JCL lines of the Océ
VarioPrint 2090 PPD, as in foomatic-db), elsewhere than Windows nothing is read, and it is logged once per printer."""

import sys

from _stub import Api, load_addon, run, submodule

PPD = """*PPD-Adobe: "4.3"
*% comment with Oce is left out
*ModelName: "Oce VarioPrint 2090PS"
*Protocols: PJL
*JCLBegin: \t"%!*OceJobBegin%!<0D><0A>%!*Oce<09>BeginTicket 2.1<0D><0A>"
*JCLToPSInterpreter: "%!*Oce<09><09>BeginBlock 1<0D><0A>%!*Oce<09><09><09>segment 1<0D><0A>
%!*Oce<09><09>EndBlock<0D><0A>%!*Oce<09><09>BeginOutput<0D><0A>%!*Oce<09><09><09>includeblock 1
%!*Oce<09><09>EndOutput<0D><0A>%!*Oce<09>EndTicket<0D><0A>%!*OceJobData%!<0D><0A>"
*End
*JCLOpenUI *JCLOCMailBox/Mailbox: PickOne
*JCLOCMailBox Automatic/Automatic (to queue):\t\t"%!*Oce<09><09>jobtype automatic<0D><0A>"
*JCLCloseUI: *JCLOCMailBox
*PageSize A4/A4: "<</PageSize [595 842]>>setpagedevice"
"""


def test_ticket_lines():
    """JCL and ticket lines with their continuation lines; page sizes and comments are left out."""
    lines = submodule("driverinfo").ticket_lines(PPD)
    assert lines[0].startswith("*ModelName:") and lines[1].startswith("*JCLBegin:")
    assert "%!*Oce<09><09>EndBlock<0D><0A>%!*Oce<09><09>BeginOutput<0D><0A>%!*Oce<09><09><09>includeblock 1" in lines
    assert any("jobtype automatic" in x for x in lines)
    assert not any(x.startswith("*PageSize") or x.startswith("*%") for x in lines)
    big = submodule("driverinfo").ticket_lines("*JCL x\n" * 1000 + ("*JCL " + "y" * 500))
    assert len(big) == 400 and all(len(x) <= 200 for x in big)


def test_not_windows_nothing_read():
    """Linux/macOS: no driver file, None – and the roll hook logs it once per printer."""
    if sys.platform == "win32":
        return
    assert submodule("driverinfo").read("Colorwave 3600-PS") is None
    api = Api()
    addon = load_addon()
    addon._DRIVER_LOGGED.clear()
    addon.log_driver(api, "Colorwave 3600-PS")
    addon.log_driver(api, "Colorwave 3600-PS")
    assert api.messages().count("driver: not read") == 1


if __name__ == "__main__":
    run(dict(globals()))
