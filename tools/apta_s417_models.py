# SPDX-License-Identifier: Apache-2.0
"""Run the frozen S416 pipeline on every eligible S417 delivery."""
import json
from pathlib import Path
import sys

from apta_s341 import require, sha
from apta_s386_capture import bound
from apta_s416_models import events, features, selected, votes
from apta_s417_capture import inputs


def rows():
    data = json.loads(bound(Path('replay.json'),
                      '0c17e8f10fb7fa49c7b050be4d5c24ad67efb00ec2926837de13b6f6407a5d6a'))
    require(len(data) == 78 and len(selected(data)) == 9, 'coverage')
    return data


if __name__ == '__main__':
    stage = sys.argv[1]
    if stage == 'features':
        features(Path(sys.argv[2]), Path(sys.argv[3]).resolve(), int(sys.argv[4]),
                 reader=rows, sources=inputs)
    elif stage == 'events':
        events(reader=rows)
    else:
        require(stage == 'votes', 'stage')
        result = votes(sys.argv[2], reader=rows)
        path = Path('votes.json')
        with path.open('x') as out:
            json.dump(result, out, allow_nan=False)
        print(sha(path.read_bytes()))
