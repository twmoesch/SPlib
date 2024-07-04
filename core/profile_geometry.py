'''Dieses Modul enthaelt Klassen zur Erstellung von Schraubenprofilobjekten'''

__version__ = '0.1'
__author__ = 'Thomas W. Moesch'

#################################
#   Importierte externe Module  #
#################################

import numpy as np
from math import pi
# import pandas as pd

#################################
#   Importierte interne Module  #
#################################
import core.misc as misc

#################################
#            Klassen            #
#################################

class Profil(object):
    def __init__(self, D1=0.1, D2=0.1, a=0.08, z1=4, z2=6):
        '''
        Parameters
        ----------
        D1 : float
            Aussendurchmesser Hauptlaeufer (m)
        D2 : float
            Aussendurchmesser Nebenlaeufer (m)
        a : float
            Achsabstand zw. HL und NL (m)
        z1 : int
            Zaehnezahl Hauptlaeufer (1)
        z2 : int
            Zaehnezahl Nebenlaeufer (1)
        '''
        self.D1 = D1
        self.D2 = D2
        self.a = a
        self.z1 = z1
        self.z2 = z2
        self.gamma_A0 = 0
        self.phi_G1 = np.arccos(((self.D1/2)**2 + self.a**2 - (self.D2/2)**2)/(self.a * self.D1))
        self.phi_G2 = np.arccos(((self.D2/2)**2 + self.a**2 - (self.D1/2)**2)/(self.a * self.D2))

        self.r_wk1 = self.a * self.z1 / (self.z1 + self.z2)
        self.r_wk2 = self.a * self.z2 / (self.z1 + self.z2)
    
    def getGehausekontur(self, ppc=100):
        '''Gib die Kontur des Gehäuses zurück'''
        phi1 = np.linspace(self.phi_G1, 2*pi - self.phi_G1, ppc)
        phi2 = np.linspace(self.phi_G2 - pi, pi - self.phi_G2, ppc)

        X1 = self.D1/2 * np.cos(phi1) 
        Y1 = self.D1/2 * np.sin(phi1)

        X2 = self.D2/2 * np.cos(phi2) + self.a
        Y2 = self.D2/2 * np.sin(phi2)

        X = np.concatenate([X1, X2])
        Y = np.concatenate([Y1, Y2])
        return X, Y

    def getWaelzkontur(self, ppc=100):
        '''Gib die Kontur der Wälzkreise zurück'''
        phi1 = np.linspace(0, 2*pi, ppc)
        phi2 = np.flip(np.linspace(-pi, pi, ppc))

        X1 = self.r_wk1 * np.cos(phi1)
        Y1 = self.r_wk1 * np.sin(phi1)

        X2 = self.r_wk2 * np.cos(phi2) + self.a
        Y2 = self.r_wk2 * np.sin(phi2)

        X = np.concatenate([X1, X2])
        Y = np.concatenate([Y1, Y2])
        return X, Y

    def getKontur(self):
        '''Gibt Kontur des Profils zurück'''
        raise NotImplementedError 

    def getZahnkontur(self):
        '''Gibt Zahnkontur des Profils zurück'''
        raise NotImplementedError

    def getZahnkonturpunkte(self):
        '''Gibt signifikante Punkte eines Zahns des Profils zurück'''
        raise NotImplementedError
    
    def getProfileingriff(self):
        '''Gibt Profileingriffspunkte für einen definierten Drehwinkel zurück'''
        raise NotImplementedError
    
    def getZahnlueckenkontur(self):
        '''Gibt die Zahlüeckenkontur für einen definierten Drehwinkel zurück'''
        raise NotImplementedError

    def getZahnlueckenflaeche(self):
        '''Gibt die Zahnlückenfläche für einen definierten Drehwinkel zurück'''
        raise NotImplementedError

    def rotiereProfilpaarPunkte(self, X, Y, isHL=False, alpha=0, **kwargs):
        '''
        Rotiere Punkte auf einem Profil um dessen Ursprung in Abhaengigkeit des Hauptlaufer Rotationswinkels

        Parameters
        ----------
        X,Y : float or 1darray of float
            X- und Y-Koordinaten zu rotierende Punkte (m)
        
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)

        alpha : float
            Rotationswinkel des Hauptlaeufers (rad)

        Returns
        -------
        X_R, Y_R : float or 1darray of float
            X- und Y-Koordinaten der rotierten Punkte (m)    
        '''

        # alpha_HL = pi + (self.gamma_A0 + alpha)
        # alpha_HL = kwargs.get('alpha_HL',(self.gamma_A0 + alpha) + pi/self.z1) # edited by Ms on 02.07.2024

        alpha_HL = kwargs.get('alpha_HL',(self.gamma_A0 + alpha))
        # alpha_NL = kwargs.get('alpha_NL',-(self.gamma_A0 + alpha + pi)*self.z1/self.z2)
        alpha_NL = kwargs.get('alpha_NL',-(alpha_HL)*self.z1/self.z2 - pi)

        if isHL:
            X_R,Y_R = misc.rotiereKontur(X, Y, alpha_HL)
        else:
            X_R,Y_R = misc.rotiereKontur(X, Y, alpha_NL)
            X_R  = X_R + self.a

        return X_R,Y_R
    
    def getSpaltflaechen(self):
        '''Gibt Spaltflächen für einen definierten Drehwinkel zurück'''
        raise NotImplementedError

class SRM_A(Profil):
    '''
    Klasse für das Erstellen von SRM-A Profilen
    
    Quelle: Rinder, 1979: Schraubenverdichter
    
    '''

    def __init__(self, D1, D2, a, z1, z2, phi1, phi2, taux,**kwargs):
        '''
        Initialisieren über Eltern-Klasse
        
        Parameters
        ----------
        D1 : float
            Kopfkreisdurchmesser Hauptlaeufer (m).
        D2 : float
            Kopfkreisdurchmesser Nebenlaeufer (m).
        a : float
            Achsabstand beider Laeufer (m).
        z1 : int
            Zaehnezahl des Hauptlaeufers (1).
        z2 : int
            Zaehnezahl des Nebenlaeufers (1).
        phi1 : float
            Zahnkopfwinkel 1 am Hauptlaeufer (rad).
        phi2 : float
            Zahnkopfwinkel 2 am Hauptlaeufer (rad).
        taux : float
            Laeuferspiel (m).       
        
        '''
        #TODO: Definition der Eingabeparameter hinzufuegen
        # Zusatzparameter 
        baseInit = kwargs.get('baseInit', False)
        
        #TODO: Abweichende Parameter als Zusatzparameter definieren **kwargs
        super().__init__(D1, D2, a, z1, z2)
        
        self.Profiltyp = 'SRM'
        self.taux = taux
        self.phi_list = [0]*15 # phi1...phi15
        self.psi_list = [0]*13 # psi1...psi13
        self.phi_list[0] = phi1
        self.phi_list[1] = phi2
        self.DW1 = 2*z1*a/(z1 + z2)
        self.DW2 = 2*a - self.DW1
        self.D2s = 0.99*D2 
        # self.D2s = D2 #edited by Thomas Moesch on 16.09.2021
        self.r1 = D1/2 - self.DW1/2
        self.r1s = self.r1 + taux
        self.r2 = self.D2s/2 - self.DW2/2
        self.r3 = self.r2 + taux
        self.d = ((self.DW1/2)**2 + self.r1**2 - self.DW1*self.r1*np.cos(pi - phi2))**(1/2)
        self.e = self.r1**2/(self.DW2*np.cos(phi1) - 2*self.r1)
        self.rho = self.e + self.r1
        self.rhos = self.rho + taux
        self.g = ((self.DW2/2)**2 + self.rho**2)**(1/2)

        self.x2M = self.DW2/2 + self.e*np.cos(phi1)
        self.y2M = -self.e*np.sin(phi1)

        self.phi_list[2] = np.arcsin((self.r1/self.d)*np.sin(self.phi_list[1]))
        self.psi_list[0] = z1/z2*self.phi_list[2]

        self.phi_G = np.arccos(((D1/2)**2 + a**2 - (D2/2)**2)/(D1*a))
        self.psi_G = np.arccos(((D2/2)**2 + a**2 - (D1/2)**2)/(D2*a))

        # Iterative Ermittlung von t2s
        ERRt2s=1
        t2s = 1
        while ERRt2s>10**-8:
            t2s0 = t2s
            t2s = self.berechne_t2s(t2s)
            ERRt2s = abs(t2s0 - t2s)
        self.t2s = t2s

        self.x2N = self.a*np.cos(t2s + self.psi_list[0]) - self.d*np.cos((z1+z2)/z1 * t2s + self.psi_list[0])
        self.y2N = self.a*np.sin(t2s + self.psi_list[0]) - self.d*np.sin((z1+z2)/z1 * t2s + self.psi_list[0])

        self.f = (self.x2N**2 + self.y2N**2)**(1/2)

        # Ermittlung weiterer Nebenlaeuferwinkel (psi)
        self.psi_list[1] = np.arctan(self.y2M/self.x2M)
        self.psi_list[2] = np.arctan(self.y2N/self.x2N)
        self.psi_list[11] = np.arcsin(self.r2/self.DW2)
        self.psi_list[3] = self.psi_list[2] - 2*self.psi_list[11]
        self.psi_list[4] = (pi + self.psi_list[2] + self.psi_list[3])/2
        self.psi_list[6] = np.arccos(((self.DW2/2)**2 + self.g**2 - self.rhos**2) / (self.g * self.DW2)) + self.psi_list[1]
        self.psi_list[7] = np.arccos((self.rhos**2+self.g**2-(self.DW2/2)**2)/(2*self.rhos*self.g)) - self.psi_list[1]
        self.psi_list[12] = np.arctan(self.rho/(self.DW2/2))
        self.psi_list[8] = self.psi_list[6] + 2*self.psi_list[11]
        self.psi_list[9] = self.psi_list[8] - pi/2 - self.psi_list[11]
        self.psi_list[10] = pi/z2 + (self.psi_list[3] + self.psi_list[8])/2
        self.psi_list[5] = -(pi/z2) + (self.psi_list[3] + self.psi_list[8])/2

        # Ermittlung weiterer Hauptläuferwinkel (phi)
        self.phi_list[3] = (z2/z1)*self.psi_list[1]
        self.phi_list[4] = (z2/z1)*self.psi_list[2]
        self.phi_list[5] = self.phi_list[2] - self.phi_list[4] + np.arccos((self.a**2 + self.d**2 - self.f**2) / (2*self.a*self.d))
        self.phi_list[6] = (z2/z1)*self.psi_list[12]
        self.phi_list[8] = np.arcsin(self.r3/self.DW1)
        self.phi_list[7] = self.phi_list[6] + self.phi_list[3] + 2*self.phi_list[8]
        self.phi_list[9] = self.phi_list[7] - self.phi_list[8] - pi/2
        self.phi_list[11] = self.phi_list[4] - 2*self.phi_list[8]
        self.phi_list[12] = self.phi_list[11] + self.phi_list[8] + pi/2
        self.phi_list[14] = pi - abs(self.phi_list[11])
        self.phi_list[10] = (pi/z1) + (self.phi_list[7] + self.phi_list[11])/2
        self.phi_list[13] = -(pi/z1) + (self.phi_list[7] + self.phi_list[11])/2

        self.F1_max = np.nan
        self.F2_max = np.nan
        self.lS1_max = np.nan
        self.lS2_max = np.nan

        if not baseInit:
            # Ermittlung der max. Zahnlueckenflaechen
            self.F1_max = self.getMaxFlaeche(isHL=True,ppg=10)
            self.F2_max = self.getMaxFlaeche(isHL=False,ppg=10)

        if self.z2>self.z1:
            self.alpha_min = -(2*pi - (self.psi_G - self.psi_list[10])*self.z2/self.z1)
        else:
            self.alpha_min = (self.psi_G - self.psi_list[5] - 2*pi)*self.z2/self.z1 

    def rotiereProfilpaarPunkte(self, X, Y, isHL=True, alpha=0):
        '''
        Rotiere Punkte auf einem Profil um dessen Ursprung in Abhaengigkeit des Hauptlaufer Rotationswinkels

        Parameters
        ----------
        X,Y : float or 1darray of float
            X- und Y-Koordinaten zu rotierende Punkte (m)
        
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)

        alpha : float
            Rotationswinkel des Hauptlaeufers (rad)

        Returns
        -------
        X_R, Y_R : float or 1darray of float
            X- und Y-Koordinaten der rotierten Punkte (m)    
        '''


        # if not isHL:
        #     X = 0 - X
        if isHL:
            Y = 0 - Y
        # alpha_HL = -(self.gamma_A0 + alpha)
        # alpha_NL = (self.gamma_A0 + alpha)*self.z1/self.z2

        # X_R, Y_R = super().rotiereProfilpaarPunkte(X, Y, isHL, alpha, alpha_HL=alpha_HL, alpha_NL=alpha_NL)
        X_R, Y_R = super().rotiereProfilpaarPunkte(X, Y, isHL, alpha)

        # if isHL:
        #     X_R,Y_R = misc.rotiereKontur(X, Y, alpha_HL)
        #     X_R  = X_R + self.a
        # else:
        #     X_R,Y_R = misc.rotiereKontur(X, Y, alpha_NL)

        return X_R,Y_R

    def berechne_t2s(self, t2s):
        term1 = (self.a**2 + self.d**2 - (self.DW2/2)*self.a*np.cos(t2s + self.psi_list[0]))/(2*self.a*self.d)
        term2 = ((self.DW2/2)*self.d*np.cos((self.z1 + self.z2)/self.z1*t2s + self.psi_list[0]))/(2*self.a*self.d)
        return self.z1/self.z2*np.arccos(term1 + term2)            

    def getZahnkontur(self, isHL=True, ppg=10,**kwargs):
        '''
        Gib die Laeuferprofilkontur eines Zahnes bzw. einer Zahnlücke (X,Y) zurueck

        Parameters
        ----------
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)
        ppg : int
            Anzahl Konturpunkte pro Winkelschritt (Punkte/°) 
        
        Returns
        -------
        X,Y : ndarray of float
            X- und Y-Koordinaten des Laeuferprofils als Array
        '''

        getKurvensegmente = kwargs.get('getKurvensegmente', False)

        if isHL:
            phi = np.linspace(-pi,pi,360*int(ppg))
            dphi = pi/180/int(ppg)

            # u1 = phi[(phi>=self.phi_list[1])*(phi<=self.phi_list[0])]
            u1 = np.linspace(self.phi_list[1],self.phi_list[0],10*ppg)
            x1_1 = self.DW1/2 + self.r1*np.cos(u1)
            y1_1 = self.r1*np.sin(u1)

            # u6 = phi[(phi>=-self.phi_list[3])*(phi<=self.phi_list[6])]
            u6 = np.linspace(-self.phi_list[3],self.phi_list[6],10*ppg)
            term1x = self.a*np.cos(u6 + self.phi_list[3]) 
            term2x = - self.g*np.cos(u6*(self.z1 + self.z2)/self.z2 + self.phi_list[3]) 
            term3x = self.rho*np.cos(u6*(self.z1 + self.z2)/self.z2 + self.phi_list[3] \
                + np.arctan((self.DW2/2)*np.sin(u6*self.z1/self.z2)/(self.g-(self.DW2/2)*np.cos(u6*self.z1/self.z2))))
            term1y = self.a*np.sin(u6 + self.phi_list[3]) 
            term2y = - self.g*np.sin(u6*(self.z1 + self.z2)/self.z2 + self.phi_list[3]) 
            term3y = self.rho*np.sin(u6*(self.z1 + self.z2)/self.z2 + self.phi_list[3] \
                + np.arctan((self.DW2/2)*np.sin(u6*self.z1/self.z2)/(self.g - (self.DW2/2)*np.cos(u6*self.z1/self.z2))))

            x1_2 = term1x + term2x + term3x
            y1_2 = term1y + term2y + term3y

            # u7 = phi[(phi>=self.phi_list[7] - pi)*(phi<=self.phi_list[9])]
            u7 = np.linspace(self.phi_list[7] - pi, self.phi_list[9],10*ppg)
            x1_3 = (self.DW1/2)*np.cos(self.phi_list[7]) + self.r3*np.cos(u7)
            y1_3 = (self.DW1/2)*np.sin(self.phi_list[7]) + self.r3*np.sin(u7)

            # u8 = phi[(phi>=self.phi_list[7])*(phi<=self.phi_list[10])]
            u8 = np.linspace(self.phi_list[7],self.phi_list[10],10*ppg)
            x1_4 = (self.DW1/2 - self.r3)*np.cos(u8)
            y1_4 = (self.DW1/2 - self.r3)*np.sin(u8)

            # u5 = phi[(phi>=self.phi_list[13])*(phi<=self.phi_list[11])]
            u5 = np.linspace(self.phi_list[13],self.phi_list[11],10*ppg)
            x1_5 = (self.DW1/2 - self.r3)*np.cos(u5)
            y1_5 = (self.DW1/2 - self.r3)*np.sin(u5)

            # u4 = phi[(phi>=self.phi_list[12])*(phi<=self.phi_list[14])]
            u4 = np.linspace(self.phi_list[12],self.phi_list[14],10*ppg)
            x1_6 = (self.DW1/2) * np.cos(self.phi_list[11]) + self.r3*np.cos(u4)
            y1_6 = (self.DW1/2) * np.sin(self.phi_list[11]) + self.r3*np.sin(u4)

            # u3 = phi[(phi>=self.phi_list[4])*(phi<=0)]
            u3 = np.linspace(self.phi_list[4],0,10*ppg)
            x1_7 = ((2*self.DW1 + self.DW2)/4)*np.cos(u3) \
                - (self.DW2/4)*np.cos((2*self.z1 + self.z2)/self.z2*u3 - 2*self.psi_list[2])
            y1_7 = ((2*self.DW1 + self.DW2)/4)*np.sin(u3) \
                - (self.DW2/4)*np.sin((2*self.z1 + self.z2)/self.z2*u3 - 2*self.psi_list[2])
            
            # u2 = phi[(phi>=-self.phi_list[4])*(phi<=self.phi_list[5])]
            u2 = np.linspace(-self.phi_list[4], self.phi_list[5],10*ppg)
            x1_8 = self.a*np.cos(u2 + self.phi_list[4]) \
                - self.f*np.cos((self.z1 + self.z2)/self.z2*u2 + self.phi_list[4])
            y1_8 = self.a*np.sin(u2 + self.phi_list[4]) \
                - self.f*np.sin((self.z1 + self.z2)/self.z2*u2 + self.phi_list[4])

            if not getKurvensegmente:
                X = np.concatenate([x1_5,np.flip(x1_6),x1_7,x1_8,x1_1,x1_2,np.flip(x1_3),x1_4])
                Y = np.concatenate([y1_5,np.flip(y1_6),y1_7,y1_8,y1_1,y1_2,np.flip(y1_3),y1_4])
            else:
                return {
                    '1': (x1_1, y1_1),
                    '2': (x1_2, y1_2),
                    '3': (np.flip(x1_3), np.flip(y1_3)),
                    '4': (x1_4, y1_4),
                    '5': (x1_5, y1_5),
                    '6': (np.flip(x1_6), np.flip(y1_6)),
                    '7': (x1_7, y1_7),
                    '8': (x1_8, y1_8),
                }
 
        else:
            psi=np.linspace(-pi,pi,360*int(ppg))
            dpsi = pi/180/int(ppg)

            # t1 = psi[(psi>=self.phi_list[1])*(psi<=self.phi_list[0])]
            t1 = np.linspace(self.phi_list[1],self.phi_list[0],10*ppg)
            x2_1 = self.DW2/2 - self.r1s*np.cos(t1)
            y2_1 = self.r1s*np.sin(t1)

            # t5 = psi[(psi>=self.phi_list[0])*(psi<=self.psi_list[7])]
            t5 = np.linspace(self.phi_list[0],self.psi_list[7],10*ppg)
            x2_2 = self.x2M - self.rhos*np.cos(t5)
            y2_2 = self.y2M + self.rhos*np.sin(t5)

            # t6 = psi[(psi>=self.psi_list[9])*(psi<=self.psi_list[8])]
            t6 = np.linspace(self.psi_list[9],self.psi_list[8],10*ppg)
            x2_3 = (self.DW2/2)*np.cos(self.psi_list[8]) + self.r2*np.cos(t6)
            y2_3 = (self.DW2/2)*np.sin(self.psi_list[8]) + self.r2*np.sin(t6)

            # t7 = psi[(psi>=self.psi_list[8])*(psi<=self.psi_list[10])]
            t7 = np.linspace(self.psi_list[8],self.psi_list[10],10*ppg)
            x2_4 = (self.D2s/2)*np.cos(t7)
            y2_4 = (self.D2s/2)*np.sin(t7)

            # t4 = psi[(psi>=self.psi_list[5])*(psi<=self.psi_list[3])]
            t4 = np.linspace(self.psi_list[5],self.psi_list[3],10*ppg)
            x2_5 = (self.D2s/2)*np.cos(t4)
            y2_5 = (self.D2s/2)*np.sin(t4)

            # t3 = psi[(psi>=self.psi_list[3])*(psi<=self.psi_list[4])]
            t3 = np.linspace(self.psi_list[3],self.psi_list[4],10*ppg)
            x2_6 = (self.DW2/2)*np.cos(self.psi_list[3]) + self.r2*np.cos(t3)
            y2_6 = (self.DW2/2)*np.sin(self.psi_list[3]) + self.r2*np.sin(t3)

            # u3 = psi[(psi>=self.phi_list[4])*(psi<=0)]
            u3 = np.linspace(self.phi_list[4],0,10*ppg)
            t8 = (self.DW2/2)*np.cos((self.z1/self.z2)*u3 - self.psi_list[2])
            x2_7 = t8*np.cos(self.psi_list[2])
            y2_7 = t8*np.sin(self.psi_list[2])

            # t2 = psi[(psi>=-self.psi_list[0])*(psi<=self.t2s)]
            t2 = np.linspace(-self.psi_list[0],self.t2s,10*ppg)

            x2_8 = self.a*np.cos(t2 + self.psi_list[0]) - self.d*np.cos((self.z1+self.z2)/self.z1*t2 + self.psi_list[0])
            y2_8 = self.a*np.sin(t2+self.psi_list[0]) - self.d*np.sin((self.z1+self.z2)/self.z1*t2 + self.psi_list[0])

            
            if not getKurvensegmente:
                X = np.concatenate([x2_5,x2_6,x2_7,np.flip(x2_8),x2_1,x2_2,x2_3,x2_4])
                Y = np.concatenate([y2_5,y2_6,y2_7,np.flip(y2_8),y2_1,y2_2,y2_3,y2_4])
            
            else:
                return {
                    '1': (x2_1, y2_1),
                    '2': (x2_2, y2_2),
                    '3': (x2_3, y2_3),
                    '4': (x2_4, y2_4),
                    '5': (x2_5, y2_5),
                    '6': (x2_6, y2_6),
                    '7': (x2_7, y2_7),
                    '8': (np.flip(x2_8), np.flip(y2_8)),
                }

        return X,Y

    def getKontur(self, isHL=True, ppg=10):
        '''
        Gib das gesamte Laeuferprofil (X,Y) zurueck mit dem Koordinatenursprung (0,0)
        
        Parameters
        ----------        
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)
        ppg : int
            Anzahl Konturpunkte pro Winkelschritt (Punkte/°) 
        
        Returns
        -------
        X,Y : ndarray of float
            X- und Y-Koordinaten des Laeuferprofils als Array
        '''

        X_ZK,Y_ZK = self.getZahnkontur(isHL, ppg)

        if isHL:
            z = self.z1
        else:
            z = self.z2

        X_list = []
        Y_list = []

        for i in range(-1,z-1):
            X_R_i, Y_R_i = misc.rotiereKontur(X_ZK,Y_ZK,i*2*pi/z)
            X_list.append(X_R_i)
            Y_list.append(Y_R_i)

        return np.concatenate(X_list), np.concatenate(Y_list)

    def getZahnkonturpunkte(self, isHL=True):
        '''
        Gib die charakteristischen Konturpunkte A-F aus

        Parameters
        ----------        
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)
        
        Returns
        -------
        dPunkte : dict of (float, float)
            Dictionary mit Punktebezeichnung ('A',...,'S') als Key und Korrdinaten (X,Y) in (m) als Value
        '''

        z1 = self.z1
        z2 = self.z2
        r1 = self.r1
        r1s = self.r1s
        r2 = self.r2
        r3 = self.r3
        a = self.a
        f = self.f
        DW1 = self.DW1
        DW2 = self.DW2
        D2s = self.D2s
        phi1 = self.phi_list[0]
        phi2 = self.phi_list[1]
        phi5 = self.phi_list[4]
        phi8 = self.phi_list[7]
        phi10 = self.phi_list[9]
        phi11 = self.phi_list[10]
        phi12 = self.phi_list[11]
        phi13 = self.phi_list[12]
        phi14 = self.phi_list[13]
        phi15 = self.phi_list[14]

        psi3 = self.psi_list[2]
        psi4 = self.psi_list[3]
        psi5 = self.psi_list[4]
        psi6 = self.psi_list[5]
        psi9 = self.psi_list[8]
        psi10 = self.psi_list[9]
        psi11 = self.psi_list[10]

        if isHL:
            X_A = DW1/2 + r1*np.cos(phi1)
            Y_A = r1*np.sin(phi1)

            X_B = DW1/2 + r1*np.cos(phi2)
            Y_B = r1*np.sin(phi2)

            X_I = (DW1/2 - r3)*np.cos(phi8)
            Y_I = (DW1/2 - r3)*np.sin(phi8)

            X_J = (DW1/2 - r3)*np.cos(phi11)
            Y_J = (DW1/2 - r3)*np.sin(phi11)

            X_K = (DW1/2)*np.cos(phi8) + r3*np.cos(phi10)
            Y_K = (DW1/2)*np.sin(phi8) + r3*np.sin(phi10)

            X_N = a - f*np.cos(-z1/z2*phi5)
            Y_N = -f*np.sin(-z1/z2*phi5) 

            X_P = (DW1/2)*np.cos(phi12) + r3*np.cos(phi13)
            Y_P = (DW1/2)*np.sin(phi12) + r3*np.sin(phi13)

            X_Q = (DW1/2)*np.cos(phi12) + r3*np.cos(phi15)
            Y_Q = (DW1/2)*np.sin(phi12) + r3*np.sin(phi15)

            X_S = (DW1/2 - r3)*np.cos(phi14)
            Y_S = (DW1/2 - r3)*np.sin(phi14)
        else:
            X_A = DW2/2 - r1s*np.cos(phi1)
            Y_A = r1s*np.sin(phi1)

            X_B = DW2/2 - r1s*np.cos(phi2)
            Y_B = r1s*np.sin(phi2)

            X_I = (D2s/2)*np.cos(psi9)
            Y_I = (D2s/2)*np.sin(psi9)

            X_J = (D2s/2)*np.cos(psi11)
            Y_J = (D2s/2)*np.sin(psi11)

            X_K = (DW2/2)*np.cos(psi9) + r2*np.cos(psi10)
            Y_K = (DW2/2)*np.sin(psi9) + r2*np.sin(psi10)

            t8 = (DW2/2)*np.cos(-psi3)
            X_N = t8*np.cos(psi3)
            Y_N = t8*np.sin(psi3)

            X_P = (DW2/2)*np.cos(psi4) + r2*np.cos(psi5)
            Y_P = (DW2/2)*np.sin(psi4) + r2*np.sin(psi5)

            X_Q = (DW2/2)*np.cos(psi4) + r2*np.cos(psi4)
            Y_Q = (DW2/2)*np.sin(psi4) + r2*np.sin(psi4)

            X_S = (D2s/2)*np.cos(psi6)
            Y_S = (D2s/2)*np.sin(psi6)
        
        X = np.array([X_A,X_B,X_I,X_J,X_K,X_N,X_P,X_Q,X_S])
        Y = np.array([Y_A,Y_B,Y_I,Y_J,Y_K,Y_N,Y_P,Y_Q,Y_S])

        dPunkte = {
            'A': (X[0],Y[0]),
            'B': (X[1],Y[1]),
            'I': (X[2],Y[2]),
            'J': (X[3],Y[3]),
            'K': (X[4],Y[4]),
            'N': (X[5],Y[5]),
            'P': (X[6],Y[6]),
            'Q': (X[7],Y[7]),
            'S': (X[8],Y[8]),
                    }

        return dPunkte

    def getMaxFlaeche(self, isHL=True, **kwargs):
        '''
        Gib die max. Zahnlueckenflaeche fuer den Hauptlaeufer bzw. Nebenlaeufer zurueck

        Parameters
        ----------
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer) 
        
        Returns
        -------
        F_max : float
            max. Zahnlueckenflaeche in m²
        '''

        # Optionale Parameter
        full = kwargs.get('full',False)
        alpha_HL = kwargs.get('alpha_HL',np.nan)

        if not full:
            if isHL and not(np.isnan(self.F1_max)):
                return self.F1_max
            elif not(isHL) and not(np.isnan(self.F2_max)):
                return self.F2_max

        ppg = kwargs.get('ppg',1000)

        X, Y = self.getKontur(isHL,ppg)
        dPunkte = self.getZahnkonturpunkte(isHL)
        dPunkte2 = dPunkte.copy()
        # dPunkte2.values() = dPunkte2.values()
        for key in dPunkte2.keys():
            Xi,Yi = dPunkte2[key]
            dPunkte2[key] = misc.rotiereKontur(Xi,Yi,2*pi/self.z1)

        phi_range = np.linspace(-pi,pi,ppg*360)

        if isHL:
            # X_K1,Y_K1 = dPunkte2['A']
            X_K1,Y_K1 = dPunkte2['B'] # geändert am 2.3.2021
            X_K2,Y_K2 = dPunkte['A']
            D_KK = self.D1
        else:
            X_K1,Y_K1 = dPunkte['S']
            X_K2,Y_K2 = dPunkte['J']
            D_KK = self.D2
            
        X_KK = (D_KK/2)*np.cos(-phi_range)
        Y_KK = (D_KK/2)*np.sin(-phi_range)

        # Polygonteile erzeugen
        X_Segm1,Y_Segm1 = misc.getSegment(X_K1,Y_K1,X_K2,Y_K2,X,Y)
        X_Segm2,Y_Segm2 = misc.getSegment(X_K1,Y_K1,X_K2,Y_K2,X_KK,Y_KK)

        X_Poly = np.concatenate([X_Segm1,X_Segm2])
        Y_Poly = np.concatenate([Y_Segm1,Y_Segm2])

        # Fläche berechnen (Gaußsche Trapezformel)
        F_max = np.sum((X_Poly[:-1] + X_Poly[1:])*(Y_Poly[:-1] - Y_Poly[1:]))/2

        if isHL:
            self.F1_max = F_max
        else:
            self.F2_max = F_max

        if full:
            return F_max,X_Poly,Y_Poly
        else:
            return F_max

    def rotiereProfil(self, isHL=True, ppg=10, alpha=0):
        '''
        RotiereProfil um dessen Ursprung in Abhaengigkeit des Hauptlaufer Rotationswinkels

        Parameters
        ----------
        X,Y : float or 1darray of float
            X- und Y-Koordinaten zu rotierende Punkte (m)
        
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)
        
        ppg : int
            Anzahl Konturpunkte pro Winkelschritt (Punkte/°)

        alpha : float
            Rotationswinkel des Hauptlaeufers (rad)

        Returns
        -------
        X_R, Y_R : float or 1darray of float
            X- und Y-Koordinaten des Profils (m)    
        '''

        X,Y = self.getKontur(isHL=isHL, ppg=ppg)
        X_R,Y_R = self.rotiereProfilpaarPunkte(X, Y, isHL, alpha)
        if isHL:
            X_R = np.flip(X_R)
            Y_R = np.flip(Y_R)

        return X_R, Y_R

class Quimby(Profil):
    '''
    Klasse für das Erstellen von Quimby Profilen
    
    Quelle: Wang et al. (2017): Study on a novel screw rotor with variable cross-section profiles for twin-screw vacuum pumps
    '''

    def __init__(self, D, a, z, Db_Df=1.0):
        '''
        Initialisieren der Quimby Klasse und der zugehörigen Geometrieparameter
        
        Parameters
        ----------
        D : float
            Kopfdurchmesser beider Laeufer (m).
        a : float
            Achsabstand beider Laeufer (m).
        z : int
            Zaehnezahl beider Laeufer (1).
        Db_Df : float
            Verhaeltnis des Basiskreisdurchmessers zum Fusskreisdurchmesser (0.5..1) (1).        
        '''
        #TODO: Definition der Eingabeparameter hinzufuegen
        super().__init__(D1=D, D2=D, a=a, z1=z, z2=z)
        self.Profiltyp = 'Qimby'
        self.Dk = D
        self.z = z
        self.Df = 2*a - D
        self.Db = self.Df * Db_Df
        self.Dw = a
        self.t_list = [0]*5 #t0,t1_EV,t2,t3,t1_ET
        self.phi_list = [0]*5 #phi0...phi4
        self.t_list[0] = ((self.Dw/self.Db)**2 - 1)**(1/2)
        self.phi_list[0] = -(self.t_list[0] - np.arctan(self.t_list[0]))
        self.t_list[2] =  ((self.Dk/self.Db)**2 - 1)**(1/2)
        self.phi_list[2] = self.t_list[2] - np.arctan(self.t_list[2]) + self.phi_list[0]
        self.theta = pi/z - self.phi_list[2]
        self.t_list[3] = np.arccos(self.Dw/self.Dk)
        self.phi_list[3] = pi/z
        self.phi_list[4] = self.theta - self.phi_list[3]
        self.deltaPhi_f = self.theta

        # Ermittlung vom Schnittpunkt der Epitrochoide mit der Evolvente
        R1 = self.Dk/2
        R2 = self.Dw/2
        #R3 = self.Df/2
        Rb = self.Db/2
        t_ET0 = self.phi_list[4]
        t_EV0 = self.phi_list[0]
        t_ET_min = -np.arccos(((2*R2)**2 + R1**2 - (R2)**2)/(4*R2*R1))
        t_ET_max = 0

        def f1(t_ET):
            return (((2*R2)**2 + R1**2 - 4*R1*R2*np.cos(t_ET)) / (Rb**2) - 1)**(1/2)

        def f2(t_ET):
            t_EV = f1(t_ET)
            return t_ET + t_ET0 - np.arctan(np.sin(t_ET)/(2*R2/R1 - np.cos(t_ET))) - (t_EV - np.arctan(t_EV) + t_EV0)

        dt = [1/180*pi,1/(60*180)*pi,1/(3600*180)*pi]
        for dt_i in dt:
            t_ET_range = np.arange(t_ET_min,t_ET_max,dt_i)
            t_ET = float(t_ET_range[np.where(abs(f2(t_ET_range))==min(abs(f2(t_ET_range))))])
            t_ET_min = t_ET - dt_i
            t_ET_max = t_ET + dt_i
        
        self.t_list[4] = t_ET
        self.t_list[1] = f1(t_ET)
        self.phi_list[1] = self.t_list[1] - np.arctan(self.t_list[1]) + self.phi_list[0]

    def getZahnkontur(self, isHL=True, ppg=10):
        '''
        Gib die Laeuferprofilkontur eines Zahnes bzw. einer Zahnlücke (X,Y) zurueck

        Parameters
        ----------        
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)
        ppg : int
            Anzahl Konturpunkte pro Winkelschritt (Punkte/°) 
        
        Returns
        -------
        X,Y : ndarray of float
            X- und Y-Koordinaten des Laeuferprofils als Array
        '''
        
        # TODO: isHL rausnehmen


        t=np.linspace(-2*pi,2*pi,720*int(ppg))

        # Evolvente
        s1 = t[(t>=self.t_list[1])*(t<=self.t_list[2])]
        x1 = (self.Db/2)*np.cos(s1 + self.phi_list[0]) \
            + (self.Db/2)*(s1)*np.sin(s1 + self.phi_list[0])
        y1 = (self.Db/2)*np.sin(s1 + self.phi_list[0]) \
            - (self.Db/2)*(s1)*np.cos(s1 + self.phi_list[0])

        # Kopfkreis
        if isHL:
            s2 = t[(t>=self.phi_list[2])*(t<=self.phi_list[3])]
        else:
            s2 = t[(t>=self.phi_list[2])*(t<=self.phi_list[2] + self.theta/2)]
        x2 = (self.Dk/2) * np.cos(s2)
        y2 = (self.Dk/2) * np.sin(s2)

        # Epitrochoid 1
        if isHL:
            phi3 = self.phi_list[3]
        else:
            phi3 = self.phi_list[4] - self.theta
        s3 = t[(t>=0)*(t<=self.t_list[3])]
        x3 = (self.Dw)*np.cos(s3 + phi3) + (self.Dk/2)*np.cos(2*s3 + pi + phi3) # Weicht von Gleichung von Wang et al. 2017 ab
        y3 = (self.Dw)*np.sin(s3 + phi3) + (self.Dk/2)*np.sin(2*s3 + pi + phi3) # Weicht von Gleichung von Wang et al. 2017 ab

        # Fusskreis
        if isHL:
            s4 = t[(t>=self.phi_list[4] - self.theta/2)*(t<=self.phi_list[4])]
        else:
            s4 = t[(t>=self.phi_list[4] - self.theta)*(t<=self.phi_list[4])]
        x4 = (self.Df/2)*np.cos(s4)
        y4 = (self.Df/2)*np.sin(s4)

        # Epitrochoid 2
        s5 = t[(t>=self.t_list[4])*(t<=0)]
        x5 = (self.Dw)*np.cos(s5 + self.phi_list[4]) \
            + (self.Dk/2)*np.cos(2*s5 + pi + self.phi_list[4]) # Weicht von Gleichung von Wang et al. 2017 ab
        y5 = (self.Dw)*np.sin(s5 + self.phi_list[4]) \
            + (self.Dk/2)*np.sin(2*s5 + pi + self.phi_list[4]) # Weicht von Gleichung von Wang et al. 2017 ab

        if isHL:
            # Fusskreis 2
            s6 = t[(t>=self.phi_list[3])*(t<=(self.phi_list[3] + self.theta/2))]
            x6 = (self.Df/2)*np.cos(s6)
            y6 = (self.Df/2)*np.sin(s6)
        else:
            # Kopfkreis 2
            s6 = t[(t>=-self.phi_list[3] - self.theta/2)*(t<=-self.phi_list[3])]
            x6 = (self.Dk/2)*np.cos(s6)
            y6 = (self.Dk/2)*np.sin(s6)  

        if isHL:
            X = np.concatenate([x4,np.flip(x5),x1,x2,np.flip(x3),x6])
            Y = np.concatenate([y4,np.flip(y5),y1,y2,np.flip(y3),y6])
        else:
            X = np.concatenate([x6,np.flip(x3),x4,np.flip(x5),x1,x2])
            Y = np.concatenate([y6,np.flip(y3),y4,np.flip(y5),y1,y2])

        return X,Y

    def getKontur(self, isHL=True, ppg=10):
        '''
        Gib das gesamte Laeuferprofil (X,Y) zurueck mit dem Koordinatenursprung (0,0)
        
        Parameters
        ----------        
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)
        ppg : int
            Anzahl Konturpunkte pro Winkelschritt (Punkte/°) 
        
        Returns
        -------
        X,Y : ndarray of float
            X- und Y-Koordinaten des Laeuferprofils als Array
        '''

        # TODO: isHL rausnehmen

        X_ZK,Y_ZK = self.getZahnkontur(isHL, ppg)

        if isHL:
            z = self.z1
        else:
            z = self.z2

        X_list = []
        Y_list = []

        for i in range(z):
            X_R_i, Y_R_i = misc.rotiereKontur(X_ZK,Y_ZK,i*2*pi/z)
            X_list.append(X_R_i)
            Y_list.append(Y_R_i)

        X = np.concatenate(X_list)
        Y = np.concatenate(Y_list) 

        return X,Y

    def rotiereProfil(self, isHL=True, ppg=10, alpha=0):
        '''
        RotiereProfil um dessen Ursprung in Abhaengigkeit des Hauptlaufer Rotationswinkels

        Parameters
        ----------
        X,Y : float or 1darray of float
            X- und Y-Koordinaten zu rotierende Punkte (m)
        
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)
        
        ppg : int
            Anzahl Konturpunkte pro Winkelschritt (Punkte/°)

        alpha : float
            Rotationswinkel des Hauptlaeufers (rad)

        Returns
        -------
        X_R, Y_R : float or 1darray of float
            X- und Y-Koordinaten des Profils (m)    
        '''

        X,Y = self.getKontur(isHL=isHL, ppg=ppg)
        X_R,Y_R = self.rotiereProfilpaarPunkte(X, Y, isHL, alpha)

        return X_R, Y_R 
    
    def getZahnkonturpunkte(self, isHL=True, alpha=0):
        '''
        Gib die charakteristischen Konturpunkte A-E in Abhaengigkeit des Hauptlaeuferrotationswinkels aus

        Parameters
        ----------        
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)
        
        alpha : float
            Rotationswinkel des Hauptlaeufers (Rad)
        
        Returns
        -------
        X,Y : 1darray of float
            X- und Y- Koordinaten der Punkte (Index 0..7 = 'A','B','Bs','C','D','Ds','E')
        dPunkte : dict of (float, float)
            Dictionary mit Punktebezeichnung ('A',...,'E') als Key und Korrdinaten (X,Y) in (m) als Value
        '''

        R1 = self.Dk/2
        R2 = self.Dw/2
        R3 = self.Df/2
        t1_ET = self.t_list[4]
        phi2 = self.phi_list[2]
        phi3 = self.phi_list[3]
        phi4 = self.phi_list[4]
        theta = self.theta

        X_A = 2*R2*np.cos(t1_ET + phi4) + R1*np.cos(2*t1_ET + pi + phi4)
        Y_A = 2*R2*np.sin(t1_ET + phi4) + R1*np.sin(2*t1_ET + pi + phi4)

        X_B = R1*np.cos(phi2)
        Y_B = R1*np.sin(phi2)

        #X_Bs = R1*np.cos(phi2 + theta/2)
        #Y_Bs = R1*np.sin(phi2 + theta/2)

        if isHL:
            X_C = R1*np.cos(phi3)
            Y_C = R1*np.sin(phi3)
        else:
            X_C = R1*np.cos(phi4-theta)
            Y_C = R1*np.sin(phi4-theta)

        if isHL:
            X_D = R3*np.cos(phi3)
            Y_D = R3*np.sin(phi3)
        else:
            X_D = R3*np.cos(phi4 - theta)
            Y_D = R3*np.sin(phi4 - theta)

        #X_Ds = R3*np.cos(phi4 - theta/2)
        #Y_Ds = R3*np.sin(phi4 - theta/2)

        X_E = R3*np.cos(phi4)
        Y_E = R3*np.sin(phi4)

        #X = np.array([X_A,X_B,X_Bs,X_C,X_D,X_Ds,X_E])
        #Y = np.array([Y_A,Y_B,Y_Bs,Y_C,Y_D,Y_Ds,Y_E])

        X = np.array([X_A,X_B,X_C,X_D,X_E])
        Y = np.array([Y_A,Y_B,Y_C,Y_D,Y_E])

        X, Y = super().rotiereProfilpaarPunkte(X,Y,isHL,alpha)

        # dPunkte = {
        #     'A': (X[0],Y[0]),
        #     'B': (X[1],Y[1]),
        #     'Bs': (X[2],Y[2]),
        #     'C': (X[3],Y[3]),
        #     'D': (X[4],Y[4]),
        #     'Ds': (X[5],Y[5]),
        #     'E': (X[6],Y[6]),
        #             }
        
        dPunkte = {
            'A': (X[0],Y[0]),
            'B': (X[1],Y[1]),
            'C': (X[2],Y[2]),
            'D': (X[3],Y[3]),
            'E': (X[4],Y[4]),
                    }

        return X, Y, dPunkte
    
    def getMaxFlaeche(self,full=False):
        '''
        Gib die max. Zahnlueckenflaeche fuer den Hauptlaeufer bzw. Nebenlaeufer zurueck

        Parameters
        ----------
        full : bool
            (optional) Wenn True wird neben der max. Flaeche auch das Polygon (X,Y) ausgegeben
        
        Returns
        -------
        F_max : float
            max. Zahnlueckenflaeche in m²
        '''

        # Optionale Parameter
        # full = kwargs.get('full',False)
        # alpha_HL = kwargs.get('alpha_HL',np.nan)

        if not full:
            try:
                return self.F_max
            except AttributeError:
                pass

        ppg = 1000

        X, Y = self.getZahnKontur(isHL=False,ppg=ppg)
        phi_range = np.linspace(-pi,pi,ppg*360)
        
        # Kopfkreis
        D_KK = self.Dk
        X_KK = (D_KK/2)*np.cos(-phi_range)
        Y_KK = (D_KK/2)*np.sin(-phi_range)

        # Segment des Kopfkreises
        X_KK,Y_KK = misc.getSegment(X[0],Y[0],X[-1],Y[-1],X_KK,Y_KK)

        # Polygonfläche
        X_Poly = np.concatenate([X,X_KK])
        Y_Poly = np.concatenate([Y,Y_KK])

        # Fläche berechnen (Gaußsche Trapezformel)
        F_max = np.sum((X_Poly[:-1] + X_Poly[1:])*(Y_Poly[:-1] - Y_Poly[1:]))/2

        if full:
            return F_max,X_Poly,Y_Poly
        else:
            return F_max

    # def rotiereProfilpaarPunkte(self, X, Y, isHL=False, alpha=0):
    #     Y = -Y
    #     # alpha_HL = self.gamma_A0 + alpha - pi/self.z1
    #     return super().rotiereProfilpaarPunkte(X, Y, isHL, alpha, alpha_HL=alpha_HL)

class Zykloid(Profil):
    '''
    Klasse zum Erstellen von Zykloid Profilen  

    Quelle: Huck & Brümmer (2014): Thermodynamical operation behaviour of screw vacuum pumps with Cycloid- and Quimby-toothed rotors
    '''
    
    def __init__(self, D, a, z):
        '''
        Initialisieren der Zykloid Klasse und der zugehörigen Geometrieparameter
        
        Parameters
        ----------
        D : float
            Kopfdurchmesser beider Laeufer (m).
        a : float
            Achsabstand beider Laeufer (m).
        z : int
            Zaehnezahl beider Laeufer (1).
        '''
        super().__init__(D1=D, D2=D, a=a, z1=z, z2=z)
        self.Profiltyp = 'Zykloid'
        self.Dk = D
        self.z = z
        self.Df = 2*a - self.Dk
        self.Dw = a
        self.DW1 = 2*a*self.z1/(self.z1 + self.z2)
        self.DW2 = 2*a*self.z2/(self.z1 + self.z2)
        self.dpsi_list = [0]*6 #dpsi0,dpsi5 ... dpsi9
        self.psi_list = [0]*6 #psi0 ... psi5
        self.dpsi_list[0] = pi/z
        self.psi_list[3] = 0
        self.psi_list[4] = 0

        self.dphi_DE = 0.5*np.arccos((10*self.Dw**2 \
            - (2*self.Dk)**2)/(6*self.Dw**2))
        self.dpsi_list[1] = self.dphi_DE \
            - np.arctan(np.sin(2*self.dphi_DE)/(3 - np.cos(2*self.dphi_DE)))

        #Iteration zu psi1 und dphi_BC
        def f(phi,psi):
            return (self.Dw - self.Df/2)*np.sin(2*phi + psi) - self.Dw*np.sin(phi + psi)
        def fdphi(phi,psi):
            return 2*(self.Dw - self.Df/2)*np.cos(2*phi + psi) - self.Dw*np.cos(phi + psi)

        # Randwerte:
        phi_max00 = np.arccos((self.Dw**2 + (self.Dw - self.Df/2)**2 \
            - (self.Dk/2)**2)/(2*self.Dw*(self.Dw - self.Df/2)))
        psi_max00 = pi/z

        # Startwerte
        phi = 0
        psi = 0
        i=0
        ERR=1

        while ERR>1/3600 and i<100:
            i+=1
            psi00 = psi
            phi00 = phi    

            # Iteration phi (NST von dfdphi)
            phi_min = -phi_max00
            phi_max = 0
            i1=0
            ERR1=1
            while ERR1>10**-12 and i1<100:
                i1+=1
                phi = (phi_max + phi_min)/2

                if fdphi(phi,psi)<0:
                    phi_min = phi
                else:
                    phi_max = phi
                ERR1 = abs(fdphi(phi,psi))
            
            # Iteration psi (NST von f)
            psi_min = -psi_max00
            psi_max = 0
            psi = 0
            i2=0
            ERR2=1
            while ERR2>10**-12 and i2<100:
                i2+=1
                psi = (psi_max + psi_min)/2

                if f(phi,psi)>0:
                    psi_min = psi
                else:
                    psi_max = psi
                ERR2 = abs(f(phi,psi))
            
            ERR = max(abs(phi-phi00),abs(psi-psi00))
        
        self.psi_list[1] = psi
        self.dphi_BC = abs(phi)

        RC_sq = self.Dw**2 + (self.Dw - self.Df/2)**2 \
            - 2*(self.Dw)*(self.Dw - self.Df/2)*np.cos(self.dphi_BC)
        self.dphi_CD = 1/2 * np.arccos((RC_sq - (self.Dw/4)**2 \
            - (self.Dw/4)**2)/(2*self.Dw/4*self.Dw/4))

        # weitere reale Winkelabstände
        self.dpsi_list[2] = self.dphi_CD \
            - np.arctan(np.sin(2*self.dphi_CD)/(np.cos(2*self.dphi_CD) + 1)) # sollte 0 sein
        self.dpsi_list[3] = abs(self.dphi_BC \
            - np.arctan(np.sin(self.dphi_BC)/(2*self.Dw/(2*self.Dw - self.Df) - np.cos(self.dphi_BC))))
        self.dpsi_list[4] = 0.5*(self.dpsi_list[0] - self.dpsi_list[1] \
            - self.dpsi_list[2] - self.dpsi_list[3])
        self.dpsi_list[5] = self.dpsi_list[4]

        # Reale Winkel
        self.psi_list[0] = self.psi_list[1] - self.dpsi_list[5]
        self.psi_list[2] = self.psi_list[1] + self.dpsi_list[3]
        self.psi_list[4] = self.psi_list[3] + self.dpsi_list[1]
        self.psi_list[5] = self.psi_list[3] + self.dpsi_list[1] + self.dpsi_list[4]

        # Fußkreiswinkel
        self.deltaPhi_f = 2*self.dpsi_list[5]

        # Gehauseverschneidungswinkel
        self.dpsi_G1 = np.arccos(((self.D2/2)**2 + self.a**2 - (self.D1/2)**2)/(2*self.a*self.D2/2))
        self.dpsi_G2 = np.arccos(((self.D1/2)**2 + self.a**2 - (self.D2/2)**2)/(2*self.a*self.D1/2))

    def getZahnkonturpunkte(self, isHL=True, alpha=0,**kwargs):
        '''
        Gib die charakteristischen Konturpunkte A-F in Abhaengigkeit des Hauptlaeuferrotationswinkels aus

        Parameters
        ----------        
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)
        
        alpha : float
            Rotationswinkel des Hauptlaeufers (Rad)
        
        Returns
        -------
        X,Y : 1darray of float
            X- und Y- Koordinaten der Punkte (Index 0..5 = 'A'...'F')
        dPunkte : dict of (float, float)
            Dictionary mit Punktebezeichnung ('A',...,'F') als Key und Korrdinaten (X,Y) in (m) als Value
        '''

        onlyDict = kwargs.get('onlyDict',False)

        psi0 = self.psi_list[0]
        psi1 = self.psi_list[1]
        psi3 = self.psi_list[3]
        psi4 = self.psi_list[4]
        psi5 = self.psi_list[5]

        X_A = self.Df/2*np.cos(psi0)
        Y_A = self.Df/2*np.sin(psi0)

        X_B = self.Df/2*np.cos(psi1)
        Y_B = self.Df/2*np.sin(psi1)

        tC = -self.dphi_BC

        X_C = (self.Dw - self.Df/2)*np.cos(2*tC + psi1 - pi) \
            + self.Dw*np.cos(tC + psi1)
        Y_C = (self.Dw - self.Df/2)*np.sin(2*tC + psi1 - pi) \
            + self.Dw*np.sin(tC + psi1)

        tD = 0
        X_D = self.Dw/4*(np.cos(tD - psi3) + np.cos(tD + psi3))
        Y_D = -self.Dw/4*(np.sin(tD - psi3) - np.sin(tD + psi3))

        X_E = self.Dk/2*np.cos(psi4)
        Y_E = self.Dk/2*np.sin(psi4)

        X_F = self.Dk/2*np.cos(psi5)
        Y_F = self.Dk/2*np.sin(psi5)

        # Gespiegelte Punkte
        X_Bs = self.Df/2*np.cos(psi0-self.dpsi_list[5])
        Y_Bs = self.Df/2*np.sin(psi0-self.dpsi_list[5])

        phi11 = self.psi_list[0] - self.dpsi_list[4]
        X_Cs = (self.Dw - self.Df/2)*np.cos(2*self.dphi_BC + phi11 - pi) \
            + self.Dw*np.cos(self.dphi_BC + phi11)
        Y_Cs = (self.Dw - self.Df/2)*np.sin(2*self.dphi_BC + phi11 - pi) \
            + self.Dw*np.sin(self.dphi_BC + phi11)

        phi12 = phi11 - self.dpsi_list[2] - self.dpsi_list[3]
        X_Ds = self.Dw/4*(np.cos(-phi12) + np.cos(phi12))
        Y_Ds = -self.Dw/4*(np.sin(-phi12) - np.sin(phi12))

        X_Es = self.Dk/2*np.cos(phi12 - self.dpsi_list[1])
        Y_Es = self.Dk/2*np.sin(phi12 - self.dpsi_list[1])

        X_Fs = self.Dk/2*np.cos(phi12 - self.dpsi_list[1] - self.dpsi_list[5])
        Y_Fs = self.Dk/2*np.sin(phi12 - self.dpsi_list[1] - self.dpsi_list[5])

        X = np.array([X_Fs,X_Es,X_Ds,X_Cs,X_Bs,X_A,X_B,X_C,X_D,X_E,X_F])
        Y = np.array([Y_Fs,Y_Es,Y_Ds,Y_Cs,Y_Bs,Y_A,Y_B,Y_C,Y_D,Y_E,Y_F])

        X, Y = super().rotiereProfilpaarPunkte(X,Y,isHL,alpha)

        # if isHL:
        #     X, Y = super().rotiereKontur(X,Y,pi)
        #     X, Y = super().rotiereKontur(X,Y,self.gamma_A0 + alpha)
        #     X = X + self.a
        # else:
        #     X, Y = super().rotiereKontur(X,Y,-self.gamma_A0 - alpha)

        dPunkte = {
            'Fs': (X[0],Y[0]),
            'Es': (X[1],Y[1]),
            'Ds': (X[2],Y[2]),
            'Cs': (X[3],Y[3]),
            'Bs': (X[4],Y[4]),
            'A': (X[5],Y[5]),
            'B': (X[6],Y[6]),
            'C': (X[7],Y[7]),
            'D': (X[8],Y[8]),
            'E': (X[9],Y[9]),
            'F': (X[10],Y[10]),
                    }

        if onlyDict:
            return dPunkte
        else:
            return X, Y, dPunkte

    def getZahnkontur(self, isHL=True, ppg=10, **kwargs):
        '''
        Gib die Laeuferprofilkontur eines Zahnes bzw. einer Zahnlücke (X,Y) zurueck

        Parameters
        ----------        
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)
        ppg : int
            Anzahl Konturpunkte pro Winkelschritt (Punkte/°) 
        
        Returns
        -------
        X,Y : ndarray of float
            X- und Y-Koordinaten des Laeuferprofils als Array
        '''

        isBase = kwargs.get('isBase',False)

        # TODO: isHL rausnehmen

        t = np.linspace(-2*pi,2*pi,720*int(ppg))

        # Epizykloide
        phi5 = self.psi_list[3]
        t5 = t[(t>=0)*(t<=self.dphi_DE)]
        x5 = self.Dw/4*(np.cos(3*t5 + phi5 - pi) + 3*np.cos(t5 + phi5))
        y5 = self.Dw/4*(np.sin(3*t5 + phi5 - pi) + 3*np.sin(t5 + phi5))

        # Hypozykloide
        phi6 = self.psi_list[3]
        t6 = t[(t>=-self.dphi_CD)*(t<=0)]
        x6 = self.Dw/4*(np.cos(t6 - phi6) + np.cos(t6 + phi6))
        y6 = -self.Dw/4*(np.sin(t6 - phi6) - np.sin(t6 + phi6))

        # Epitrochoide
        phi7 = self.psi_list[1]
        t7 = t[(t>=-self.dphi_BC)*(t<=0)]
        x7 = (self.Dw - self.Df/2)*np.cos(2*t7 + phi7 - pi) \
            + self.Dw*np.cos(t7 + phi7)
        y7 = (self.Dw - self.Df/2)*np.sin(2*t7 + phi7 - pi) \
            + self.Dw*np.sin(t7 + phi7)

        # Kopfkreis
        t8 = t[(t>=self.psi_list[4])*(t<=self.psi_list[5])]
        x8 = self.Dk/2*np.cos(t8)
        y8 = self.Dk/2*np.sin(t8)

        # Fusskreis
        t9 = t[(t>=self.psi_list[0])*(t<=self.psi_list[1])]
        x9 = self.Df/2*np.cos(t9)
        y9 = self.Df/2*np.sin(t9)

        if isBase:
            X = np.concatenate([x9,np.flip(x7),x6,x5,x8])
            Y = np.concatenate([y9,np.flip(y7),y6,y5,y8])
            return X,Y


        if isHL:
            # Kopfkreis
            t10 = t[(t>=self.psi_list[5])*(t<=self.psi_list[5]+self.dpsi_list[5])]
            x10 = self.Dk/2*np.cos(t10)
            y10 = self.Dk/2*np.sin(t10)

            # Epizykloid
            phi11 = self.psi_list[5] + self.dpsi_list[5] + self.dpsi_list[1]
            t11 = t[(t>=-self.dphi_DE)*(t<=0)]
            x11 = self.Dw/4*(np.cos(3*t11 + phi11 - pi) + 3*np.cos(t11 + phi11))
            y11 = self.Dw/4*(np.sin(3*t11 + phi11 - pi) + 3*np.sin(t11 + phi11))

            # Hypozykloid
            phi12 = phi11
            t12 = t[(t>=0)*(t<=self.dphi_CD)]
            x12 = self.Dw/4*(np.cos(t12 - phi12) + np.cos(t12 + phi12))
            y12 = -self.Dw/4*(np.sin(t12 - phi12) - np.sin(t12 + phi12))

            # Epitrochoid
            phi13 = phi11 + self.dpsi_list[2] + self.dpsi_list[3]
            t13 = t[(t>=0)*(t<=self.dphi_BC)]
            x13 = (self.Dw - self.Df/2)*np.cos(2*t13 + phi13 - pi) + self.Dw*np.cos(t13 + phi13)
            y13 = (self.Dw - self.Df/2)*np.sin(2*t13 + phi13 - pi) + self.Dw*np.sin(t13 + phi13)

            # Fusskreis
            t14 = t[(t>=self.psi_list[0] + 2*self.dpsi_list[0] - self.dpsi_list[4])\
                *(t<=self.psi_list[0] + 2*self.dpsi_list[0])]
            x14 = self.Df/2*np.cos(t14)
            y14 = self.Df/2*np.sin(t14)

            X = np.concatenate([x9,np.flip(x7),x6,x5,x8,x10,x11,x12,np.flip(x13),x14])
            Y = np.concatenate([y9,np.flip(y7),y6,y5,y8,y10,y11,y12,np.flip(y13),y14])

        else:
            # Fusskreis
            t10 = t[(t>=self.psi_list[0] - self.dpsi_list[4])*(t<=self.psi_list[0])]
            x10 = self.Df/2*np.cos(t10)
            y10 = self.Df/2*np.sin(t10)

            # Epitrochoid
            phi11 = self.psi_list[0] - self.dpsi_list[4]
            t11 = t[(t>=0)*(t<=self.dphi_BC)]
            x11 = (self.Dw - self.Df/2)*np.cos(2*t11 + phi11 - pi) + self.Dw*np.cos(t11 + phi11)
            y11 = (self.Dw - self.Df/2)*np.sin(2*t11 + phi11 - pi) + self.Dw*np.sin(t11 + phi11)

            # Hypozykloid
            phi12 = phi11 - self.dpsi_list[2] - self.dpsi_list[3]
            t12 = t[(t>=0)*(t<=self.dphi_CD)]
            x12 = self.Dw/4*(np.cos(t12 - phi12) + np.cos(t12 + phi12))
            y12 = -self.Dw/4*(np.sin(t12 - phi12) - np.sin(t12 + phi12))

            # Epizykloid
            phi13 = phi12
            t13 = t[(t>=-self.dphi_DE)*(t<=0)]
            x13 = self.Dw/4*(np.cos(3*t13 + phi13 - pi) + 3*np.cos(t13 + phi13))
            y13 = self.Dw/4*(np.sin(3*t13 + phi13 - pi) + 3*np.sin(t13 + phi13))

            # Kopfkreis
            t14 = t[(t>=phi12 - self.dpsi_list[1] - self.dpsi_list[5])\
                *(t<=phi12 - self.dpsi_list[1])]
            x14 = self.Dk/2*np.cos(t14)
            y14 = self.Dk/2*np.sin(t14)

            X = np.concatenate([x14,x13,x12,np.flip(x11),x10,x9,np.flip(x7),x6,x5,x8])
            Y = np.concatenate([y14,y13,y12,np.flip(y11),y10,y9,np.flip(y7),y6,y5,y8])

        return X,Y 

    def getKontur(self, isHL=True, ppg=10):
        '''
        Gib das gesamte Laeuferprofil (X,Y) zurueck mit dem Koordinatenursprung (0,0)
        
        Parameters
        ----------        
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)
        ppg : int
            Anzahl Konturpunkte pro Winkelschritt (Punkte/°) 
        
        Returns
        -------
        X,Y : ndarray of float
            X- und Y-Koordinaten des Laeuferprofils als Array
        '''

        # TODO: isHL rausnehmen

        X_ZK,Y_ZK = self.getZahnkontur(isHL, ppg)

        X_list = []
        Y_list = []

        for i in range(self.z):
            X_R_i, Y_R_i = misc.rotiereKontur(X_ZK,Y_ZK,i*2*pi/self.z)
            X_list.append(X_R_i)
            Y_list.append(Y_R_i)

        return np.concatenate(X_list), np.concatenate(Y_list)
    
    def rotiereProfil(self, isHL=True, ppg=10, alpha=0):
        '''
        RotiereProfil um dessen Ursprung in Abhaengigkeit des Hauptlaufer Rotationswinkels

        Parameters
        ----------
        X,Y : float or 1darray of float
            X- und Y-Koordinaten zu rotierende Punkte (m)
        
        isHL : bool
            Wenn True, dann handelt es sich um das Hauptlaeuferprofil (sonst Nebenlaeufer)
        
        ppg : int
            Anzahl Konturpunkte pro Winkelschritt (Punkte/°)

        alpha : float
            Rotationswinkel des Hauptlaeufers (rad)

        Returns
        -------
        X_R, Y_R : float or 1darray of float
            X- und Y-Koordinaten des Profils (m)    
        '''

        X,Y = self.getKontur(isHL=isHL, ppg=ppg)
        X_R,Y_R = self.rotiereProfilpaarPunkte(X, Y, isHL, alpha)

        return X_R, Y_R 
    
    def getMaxFlaeche(self,full=False):
        '''
        Gib die max. Zahnlueckenflaeche fuer den Hauptlaeufer bzw. Nebenlaeufer zurueck

        Parameters
        ----------
        full : bool
            (optional) Wenn True wird neben der max. Flaeche auch das Polygon (X,Y) ausgegeben
        
        Returns
        -------
        F_max : float
            max. Zahnlueckenflaeche in m²
        '''

        if not full:
            try:
                return self.F_max
            except AttributeError:
                pass

        ppg = 1000

        X, Y = self.getZahnKontur(isHL=False,ppg=ppg)
        phi_range = np.linspace(-pi,pi,ppg*360)
        
        # Kopfkreis
        D_KK = self.Dk
        X_KK = (D_KK/2)*np.cos(-phi_range)
        Y_KK = (D_KK/2)*np.sin(-phi_range)

        # Segment des Kopfkreises
        X_KK,Y_KK = misc.getSegment(X[0],Y[0],X[-1],Y[-1],X_KK,Y_KK)

        # Polygonfläche
        X_Poly = np.concatenate([X,X_KK])
        Y_Poly = np.concatenate([Y,Y_KK])

        # Fläche berechnen (Gaußsche Trapezformel)
        F_max = np.sum((X_Poly[:-1] + X_Poly[1:])*(Y_Poly[:-1] - Y_Poly[1:]))/2

        if full:
            return F_max,X_Poly,Y_Poly
        else:
            return F_max

    # def rotiereProfilpaarPunkte(self, X, Y, isHL=True, alpha=0):
    #     Y = 0 - Y
    #     X_R, Y_R = super().rotiereProfilpaarPunkte(X, Y, isHL, alpha)
    #     return X_R, Y_R