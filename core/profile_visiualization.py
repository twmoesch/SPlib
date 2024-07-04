from matplotlib.axes import Axes
import numpy as np

import core.misc as misc
from core.profile_geometry import Profil, SRM_A

#TODO: Unterteilen in einzelne Plots (Gehäuse, Wälzkreise, Profile, Zahnprofile, ...)

def plot_profile(profile:Profil, ax:Axes):
    
    # housing
    Xh, Yh = profile.getGehausekontur()

    # pitch circles
    Xp, Yp = profile.getWaelzkontur()
    
    # male rotor
    Xmz,Ymz = profile.getZahnkontur(isHL=True, ppg=10)
    Xmz,Ymz = profile.rotiereProfilpaarPunkte(Xmz,Ymz,isHL=True,alpha=0)
    
    Xm,Ym = profile.getKontur(isHL=True, ppg=10)
    Xm,Ym = profile.rotiereProfilpaarPunkte(Xm,Ym,isHL=True,alpha=0)

    # if isinstance(profile, SRM_A):
    # Xmz = profile.a - Xmz
    # Xm = profile.a - Xm
    # else:
    #     Xmz,Ymz = profile.rotiereProfilpaarPunkte(Xmz,Ymz,isHL=True,alpha=0)


    # female rotor
    Xfz,Yfz = profile.getZahnkontur(isHL=False, ppg=10)
    Xfz,Yfz = profile.rotiereProfilpaarPunkte(Xfz,Yfz,isHL=False,alpha=0)

    Xf,Yf = profile.getKontur(isHL=False, ppg=10)
    Xf,Yf = profile.rotiereProfilpaarPunkte(Xf,Yf,isHL=False,alpha=0)


    ax.plot(Xh, Yh, '-', color='0.5')
    ax.plot(np.flip(Xm),np.flip(Ym), '-', color='0.8')
    ax.plot(Xf,Yf, '-', color='0.8')
    ax.plot(np.flip(Xmz), np.flip(Ymz), 'b-', lw=2)
    ax.plot(Xfz, Yfz, 'r-', lw=2)
    ax.plot(Xp,Yp,':', color='0.5')

    return None


if __name__ == '__main__':
    from math import pi
    import matplotlib.pyplot as plt
    srm = SRM_A(D1=0.102, D2=0.102, a=0.08, z1=4, z2=6, phi1=9*pi/180, phi2=-10*pi/180, taux=0)
    fig, ax = plt.subplots()
    ax = plot_profile(srm, ax)
    plt.axis('equal')
    plt.show()