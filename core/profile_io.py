import numpy as np
from pathlib import Path
import pandas as pd
from math import pi

import core
from core.profile_geometry import Profil, Zykloid, SRM_A, Quimby
import core.misc as misc

input_file = Path(core.__file__).parent.parent.joinpath('data').joinpath('profile_data.csv')
results_filepath = Path(core.__file__).parent.parent.joinpath('results')


def read_profile_data(file_dir:Path=input_file, profile_name:str=None):
    df = pd.read_csv(file_dir, sep=';', header=0)
    if profile_name==None:
        return df
    else:
        return df.loc[df['name'] == profile_name].squeeze(axis=0)

def write_profile_data(file_dir:Path=input_file, profile_name:str='SRM46', data:dict=dict()):
    df = pd.read_csv(file_dir, sep=';', header=0)
    if any(df['name']==profile_name):
        df = df.drop(df[df['name'] == profile_name].index)
    data_to_write=dict(name=profile_name)
    data_to_write.update(data)
    df2 = pd.DataFrame([pd.Series(data=data_to_write)])
    df = pd.concat([df,df2], ignore_index=True)
    df.to_csv(file_dir, sep=';', mode='w', index=False)
    return None


def generate_profiles(profile_data:pd.Series):
    if profile_data['type'] == 'SRM-A':
        profile = SRM_A(
            D1=profile_data['D1'],
            D2=profile_data['D2'],
            a=profile_data['a'],
            z1=profile_data['z1'],
            z2=profile_data['z2'],
            phi1=profile_data['phi1']*pi/180,
            phi2=profile_data['phi2']*pi/180,
            taux=profile_data['taux'])
    elif profile_data['type'] == 'Zykloid':
        profile = Zykloid(
            D=profile_data['D1'],
            a=profile_data['a'],
            z=profile_data['z1']
            )
    elif profile_data['type'] == 'Quimby':
        profile = Quimby(
            D=profile_data['D1'],
            a=profile_data['a'],
            z=profile_data['z1'],
            Db_Df=profile_data['Db_Df']
            )
    
    return profile

def export_profiles(profile:Profil, export_folder:Path=results_filepath, reduced_NoP=False, profile_name:str='SRM46', isHL=True, file_format='txt'):
    '''
    Exportiert das Profil in einen gewählten Ordner

    Parameters:
    -----------
    profile : core.Profil
        Profilobjekt das exportiert werden soll (z.B. der Klassen SRM-A, Zykloid oder Quimby)
    export_folder : Pathlib.Path
        Pfad des Ordners in den die Profildatei exportiert werden soll
    reduced_NoP : boolean
        Wenn True werden die Anzahl der Punkte auf dem Profil reduziert
    profile_name : str
        Name des Profils unter dem er im Ordner abgespeichert wird
    isHL : str
        Wenn True wird das Hauptläufer(Male)-Profil exportiert, wenn False wird das Nebenläufer(Female)-Profil exportiert
    file_format : str
        Dateiformat der exportierten Dateien: '.dat' (SCORG), '.sldcrv' (SolidWorks), '.txt' (allgemein)
    
    '''

    if file_format == 'dat':
        X,Y = profile.getZahnkontur(isHL=isHL, ppg=10)
    else:
        X,Y = profile.getKontur(isHL=isHL, ppg=10)
    X,Y = profile.rotiereProfilpaarPunkte(X,Y,isHL=isHL,alpha=0)

    X,Y = misc.remove_duplicates(X,Y)
    X,Y = misc.remove_close_points(X,Y)

    # if not isHL:
    #     X = X + profile.a
    if reduced_NoP:
        X, Y = misc.reducePoints(X,Y,rmax=0.002)
    Z = np.zeros(X.size)

    if isinstance(profile, SRM_A):
        X = np.flip(X)
        Y = np.flip(Y)
    elif isinstance(profile, Zykloid) and not isHL:
        X = np.flip(X)
        Y = np.flip(Y)
    
    if not isHL:
        X = X - profile.a

    # if isinstance(profile, SRM_A):
    #     data = {'X':np.flip(X)*1000, 'Y':np.flip(Y)*1000, 'Z':Z}
    # else:
    #     data = {'X':X*1000, 'Y':Y*1000, 'Z':Z}
    
    data = {'X':X*1000, 'Y':Y*1000, 'Z':Z}
    
    df = pd.DataFrame(data=data)

    if isHL:
        profile_ext = 'male'
    else:
        profile_ext = 'female'
        
    if reduced_NoP:
        file_ext = '_red'
    else:
        file_ext = ''
    
    filename = str(export_folder.joinpath('{0}_{1}{2}.{3}'.format(profile_name,profile_ext,file_ext,file_format)))
    
    df.to_csv(filename,sep='\t',header=False,index=False)
    return None



