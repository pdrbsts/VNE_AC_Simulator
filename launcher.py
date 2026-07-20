# Source Generated with Decompyle++
# File: extract/AC_SIM.exe_extracted/launcher.pyc (Python 3.9)

import argparse
import sys
from PyQt6.QtWidgets import QApplication

import qthreadServer
from WidgetIf import WidgetIf


def main():
    parser = argparse.ArgumentParser(
        description='AC simulator. By default the command server serves HTTP '
                    'on port 80 and HTTPS on port 443 at the same time.')
    # Both ports are privileged on macOS and Linux, so none of these removes
    # the need for sudo there.
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        '--both', dest='mode', action='store_const', const='both',
        help='serve HTTP on port 80 and HTTPS on port 443 at the same time '
             '(the default).')
    mode.add_argument(
        '--http', dest='mode', action='store_const', const='http',
        help='serve plain HTTP on port 80 only; server.pem is not used.')
    mode.add_argument(
        '--https', dest='mode', action='store_const', const='https',
        help='serve HTTPS on port 443 only.')
    parser.set_defaults(mode='both')
    # Anything we do not recognise is left for Qt (-platform, -style, ...), which
    # spells its options with a single dash. A stray '--something' is far more
    # likely to be a typo of ours -- and silently falling back to the default
    # pair of listeners would be a nasty way to find out.
    args, qt_args = parser.parse_known_args()
    for a in qt_args:
        if a.startswith('--'):
            parser.error('unrecognized argument: %s' % a)

    # Must happen before WidgetIf builds the server thread. The port numbers
    # stay in qthreadServer; this only narrows the set of listeners.
    if args.mode == 'http':
        qthreadServer.LISTENERS = [qthreadServer.HTTP]
    elif args.mode == 'https':
        qthreadServer.LISTENERS = [qthreadServer.HTTPS]

    app = QApplication(sys.argv[:1] + qt_args)
    ui = WidgetIf()
    ui.show()
    ui.setVisible(True)
    app.exec()


if __name__ == '__main__':
    main()
