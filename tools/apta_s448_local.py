# SPDX-License-Identifier: Apache-2.0
"""Build a private madmom copy with lossless, bounded Viterbi backpointers."""
from pathlib import Path
import shutil
import sys
import sysconfig

import numpy
from setuptools import Extension, setup
from Cython.Build import cythonize

from apta_s386_capture import bound


if __name__ == '__main__':
    source = Path(sys.argv.pop(1))/'neural-reference-20261022/madmom/madmom/ml/hmm.pyx'
    data = bound(source, '0c1ff63bd9c23e66169246546ac7ba9ad8acc3fdf9b9bab57b42c00e6326500a')
    src = data.decode()
    start = src.index('cdef uint32_t [:, ::1] bt_pointers')
    end = src.index('# define counters', start)
    block = src[start:end].replace('uint32_t', 'np.uint16_t').replace('np.uint32', 'np.uint16')
    # Only predecessor state IDs are narrowed. Probability, path and loop
    # types stay unchanged, including the original tie ordering.
    guard = """if num_states > 65536 or np.max(tm.states) >= num_states:
            raise ValueError('unsupported HMM state range')
        """
    installed = Path(sysconfig.get_paths()['platlib'])/'madmom'
    shutil.copytree(installed, 'madmom', ignore=shutil.ignore_patterns('hmm.*.so', '__pycache__'))
    path = Path('madmom/ml/hmm.pyx')
    path.write_text(src[:start]+guard+block+src[end:])
    ext = Extension('madmom.ml.hmm', [str(path)], include_dirs=[numpy.get_include()])
    setup(name='s448-local', packages=[], ext_modules=cythonize([ext], language_level=3))
