"""R4-T1. Toy library bulletin histories, no distribution or consensus."""
import csv
from itertools import product
from hashlib import sha256
import sys


def archive(history):
    return sha256(history.encode('ascii')).hexdigest()


def linked(history):
    previous = b''
    for bit in history:
        previous = sha256(previous + bit.encode('ascii')).digest()
    return previous.hex()


def last_known(history, reference, digest):
    assert digest(history) == reference
    return history[-1]


writer = csv.writer(sys.stdout, lineterminator='\n')
writer.writerow(['prefix', 'actual', 'archive_ref', 'linked_ref', 'archive_answer',
                 'linked_answer', 'informed', 'archive_edit_detected', 'linked_edit_detected'])
for values in product('01', repeat=4):
    history = ''.join(values)
    changed = history[0] + str(1 - int(history[1])) + history[2:]
    references = archive(history), linked(history)
    answers = (last_known(history, references[0], archive),
               last_known(history, references[1], linked))
    flags = int(archive(changed) != references[0]), int(linked(changed) != references[1])
    for actual in '01':
        writer.writerow([history, actual, *references, *answers, actual, *flags])
