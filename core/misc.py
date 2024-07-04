'''Dieses Modul enthaelt Methoden zur Bearbeitung von 2D Kurven'''

__version__ = '0.1'
__author__ = 'Thomas W. Moesch'

###########################
#    Importierte Module   #
###########################

import numpy as np
from numpy import sin,cos

#################################
#    Mathematische Funktionen   #
#################################

def getSegment(X1, Y1, X2, Y2, X_Kontur, Y_Kontur):
    '''
    Gib das Segment einer Kontur zwischen zwei gegebenen Punkten 1 und 2 zurück

    Parameters
    ----------
    X1,Y1 : float
        X- und Y-Koordinate des ersten Punktes (m)
    X2,Y2 : float
        X- und Y-Koordinate des zweiten Punktes (m)
    X_Kontur,Y_Kontur : 1darray of float
        X- und Y-Koordinaten der Kontur (m)

    Returns
    -------
    X_Segm, Y_Segm : 1darray of float
        X- und Y-Koordinaten des Segments (m)    
    '''
    try:
        diff1 = ((X_Kontur - X1)**2 + (Y_Kontur - Y1)**2)**(1/2)
        diff2 = ((X_Kontur - X2)**2 + (Y_Kontur - Y2)**2)**(1/2)

        pos1 = int(np.where(diff1 == min(diff1))[0][0])
        pos2 = int(np.where(diff2 == min(diff2))[0][0])

        if pos1<pos2:
            return X_Kontur[pos1:pos2], Y_Kontur[pos1:pos2]
        else:
            return X_Kontur[pos2:pos1], Y_Kontur[pos2:pos1]

    except: # edited by Thomas Moesch on 16.09.2021
            return X_Kontur,Y_Kontur

def reducePoints(X,Y,**kwargs):
    Xred,Yred = X.copy(),Y.copy()
    rmax = kwargs.get('rmax',np.median((np.diff(X)**2+np.diff(Y)**2)**(1/2)))
    i=0
    while i<len(Xred):
    # for i,X_i in enumerate(Xred):
    #     try:
        dist = ((Xred[i]-Xred)**2 + (Yred[i]-Yred)**2)**(1/2)
        Xred = np.append(np.ones(1)*Xred[i],Xred[dist>=rmax])
        Yred = np.append(np.ones(1)*Yred[i],Yred[dist>=rmax])
        i+=1
        # except IndexError:
    if any(X[-1]==Xred):
        return Xred,Yred
    else:
        return np.append(X[-1],Xred),np.append(Y[-1],Yred)

def remove_close_points(X,Y, min_dist=1e-5):
    lim = np.logical_not(np.logical_and(np.abs(np.diff(X))<=min_dist,np.abs(np.diff(Y))<=min_dist))
    X = X[:-1][lim] 
    Y = Y[:-1][lim]
    return X,Y

def remove_duplicates(X,Y):
    lim = np.logical_not(np.logical_and(np.diff(X)==0,np.diff(Y)==0))
    X = X[:-1][lim] 
    Y = Y[:-1][lim]
    return X,Y

def rotiereKontur(X,Y,gamma=0.0,X0=0,Y0=0):
        '''
        Rotiere eine gegebene Kontur (X,Y) um den Winkel gamma und um den Koordinatenursprung (0,0)

        Parameters
        ----------
        X,Y : 1darray of float
            X- und Y-Koordinaten der Kontur (m)
        gamma : float
            Drehwinkel (rad)

        Returns
        -------
        X_R, Y_R : 1darray of float
            X- und Y-Koordinaten der rotierten Kontur (m)    
        '''
        # X_rot = X*np.cos(gamma) - Y*np.sin(gamma)
        # Y_rot = X*np.sin(gamma) + Y*np.cos(gamma)
        # M_rot = np.array([[cos(gamma), -sin(gamma)],[sin(gamma),cos(gamma)]])
        # [X_rot, Y_rot] = np.array([X - X0, Y - Y0])*M_rot
        # X_rot = X*cos(gamma) - Y*sin(gamma)
        # Y_rot = X*sin(gamma) + Y*cos(gamma)
        X_rot = (X - X0)*cos(gamma) - (Y - Y0)*sin(gamma) + X0
        Y_rot = (X - X0)*sin(gamma) + (Y - Y0)*cos(gamma) + Y0
         
        return X_rot, Y_rot
