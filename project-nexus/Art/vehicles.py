"""Build every vehicle: exports Resources/Models/vehicles/*.nxm and Docs/previews/vehicle_*.png.

python Art/vehicles.py                 all
python Art/vehicles.py kestrel traffic only these scripts (kestrel, rally, colossus, bastion, sprinter, traffic, flyers)
Drafts without export: python Art/vehicles_<name>.py   (12 samples, written to $NEXUS_TMP)
"""
import os, subprocess, sys
ALL = ['kestrel', 'colossus', 'bastion', 'sprinter', 'traffic', 'flyers', 'rally']
if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    for n in sys.argv[1:] or ALL: subprocess.run([sys.executable, os.path.join(here, f'vehicles_{n}.py'), 'x', 'final'], check=True)
