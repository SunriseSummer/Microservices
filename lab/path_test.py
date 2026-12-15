"""Capture the two short experiments used in chapters one and two.

Run after build.sh with the stdx library directory on LD_LIBRARY_PATH.
Use --record to regenerate the checked-in exercise data.
"""
import json
import sys
from verify import here, launch, request


def sample(key, seat, delay, expected):
    status, body = request(key, seat=seat, slow=delay)
    result, count = request(count=True)
    if result != 200 or (status, body, count) != expected:
        raise AssertionError((result, status, body, count, expected))
    return dict(key=key, seat=seat, delay=delay, status=status,
                body=body, count=int(count))


def main():
    with open(here / 'runtime.log', 'w') as log:
        # A successful reservation, a restart of just the HTTP entry point,
        # and a hard stop of the owner of the mutable state.
        with launch('inventory', 8101, log) as stock:
            with launch('booking', 8100, log):
                initial = sample('K7', 'A7', False, (201, 'held:A7', '1'))
            with launch('booking', 8100, log):
                restart = sample('K7', 'A7', False, (201, 'held:A7', '1'))
                stock.terminate()
                stock.wait(timeout=4)
                offline = request('K7')
                if offline != (502, 'unknown'):
                    raise AssertionError(offline)
        # Clean slate for the four-row response matrix.
        with launch('inventory', 8101, log), launch('booking', 8100, log):
            if request(count=True) != (200, '0'):
                raise AssertionError('state survived an inventory restart')
            matrix = [
                sample('K7', 'A7', True, (504, 'unknown', '1')),
                sample('K7', 'A7', False, (201, 'held:A7', '1')),
                sample('K7', 'A8', False, (409, 'key_mismatch', '1')),
                sample('K8', 'A7', False, (409, 'taken', '1')),
            ]
    data = dict(initial=initial, entry_restarted=restart,
                inventory_down=list(offline), cases=matrix)
    capture = here / 'evidence.json'
    if sys.argv[1:] == ['--record']:
        capture.write_text(json.dumps(data, indent=2) + '\n')
    if json.loads(capture.read_text()) != data:
        raise AssertionError('HTTP results differ from the animation')
    print('entry restart          201 held:A7, count=1')
    print('inventory offline      502 unknown')
    print('four requests          504 201 409 409, counts=1 1 1 1')
    print('PASS')


if __name__ == '__main__':
    main()
