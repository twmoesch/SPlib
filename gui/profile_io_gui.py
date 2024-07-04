from optparse import Values
import tkinter as tk
from tkinter import filedialog, ttk
from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg, NavigationToolbar2Tk)

from matplotlib.figure import Figure

from pathlib import Path

import core
from core import profile_io as io
from core import profile_visiualization as visual


######################
## global Variables ##
######################
input_folder = Path(core.__file__).parent.parent.joinpath('data')
input_file_name = 'profile_data.CSV'
output_folder = Path(core.__file__).parent.parent.joinpath('results')




#############
## METHODS ##
#############

def load_geom_data(file_dir:str=''):
    if file_dir=='':
        file_dir = filedialog.askopenfilename(initialdir=input_folder,initialfile=input_file_name, filetypes=[("CSV Files", "*.csv"),("Text Files", "*.txt")])
    ent_filedir.delete(0, tk.END); ent_filedir.insert(0,file_dir)
    # update_geom_data()
    data = io.read_profile_data(file_dir)
    cmb_name['values'] = data['name'].to_list()
    return None

def read_geom_data():
    type = ent_type.get()
    D1 = float(ent_D1.get())/1000
    D2 = float(ent_D2.get())/1000
    a = float(ent_a.get())/1000
    z1 = int(ent_z1.get())
    z2 = int(ent_z2.get())
    phi1 = float(ent_phi1.get())
    phi2 = float(ent_phi2.get())
    taux = float(ent_taux.get())*1e-6
    Db_Df = float(ent_Db_Df.get())

    data = dict(type=type,D1=D1, D2=D2, a=a, z1=z1, z2=z2, phi1=phi1, phi2=phi2, taux=taux, Db_Df=Db_Df)
    return data

def update_geom_data():
    file_dir = ent_filedir.get()
    if file_dir=='':
        load_geom_data()
        return None
    
    # profile_name = ent_name.get()
    profile_name = cmb_name.get()
    # if profile_name=='':
    #     profile_name='SRM46'
    #     ent_name.insert(0, profile_name)
    
    data=io.read_profile_data(file_dir, profile_name)

    ent_type.delete(0, tk.END); ent_type.insert(0,str(data['type']))
    ent_D1.delete(0, tk.END); ent_D1.insert(0,str(data['D1']*1000))
    ent_D2.delete(0, tk.END); ent_D2.insert(0,str(data['D2']*1000))
    ent_z1.delete(0, tk.END); ent_z1.insert(0,str(data['z1']))
    ent_z2.delete(0, tk.END); ent_z2.insert(0,str(data['z2']))
    ent_a.delete(0, tk.END); ent_a.insert(0,str(data['a']*1000))
    ent_phi1.delete(0, tk.END); ent_phi1.insert(0,str(data['phi1']))
    ent_phi2.delete(0, tk.END); ent_phi2.insert(0,str(data['phi2']))
    ent_taux.delete(0, tk.END); ent_taux.insert(0,str(data['taux']*1e6))
    ent_Db_Df.delete(0, tk.END); ent_Db_Df.insert(0,str(data['Db_Df']))

    return None

def plot_profile(canvas,ax):
    data = read_geom_data()
    profile=io.generate_profiles(data)
    ax.clear()
    visual.plot_profile(profile,ax)
    ax.axis('equal')
    canvas.draw()
    return None

def save_profile():
    file_dir = ent_filedir.get()
    if file_dir=='':
        file_dir = filedialog.askopenfilename(initialdir=input_folder,initialfile=input_file_name, filetypes=[("CSV Files", "*.csv"),("Text Files", "*.txt")])
        ent_filedir.delete(0, tk.END); ent_filedir.insert(0,file_dir)

    data = read_geom_data()
    # profile_name = ent_name.get()
    profile_name = cmb_name.get()
    io.write_profile_data(file_dir, profile_name, data)
    load_geom_data(file_dir=file_dir)
    cmb_name.set(profile_name)

    return None

def export_profiles():
    data = read_geom_data()
    profile=io.generate_profiles(data)
    folder_export_dir = Path(filedialog.askdirectory(initialdir=output_folder))
    # profile_name = ent_name.get()
    profile_name = cmb_name.get()
    for file_format in ['txt', 'dat', 'sldcrv']:
        io.export_profiles(profile, folder_export_dir, reduced_NoP=False, profile_name=profile_name, isHL=True, file_format=file_format)
        io.export_profiles(profile, folder_export_dir, reduced_NoP=True, profile_name=profile_name, isHL=True, file_format=file_format)
        io.export_profiles(profile, folder_export_dir, reduced_NoP=False, profile_name=profile_name, isHL=False, file_format=file_format)
        io.export_profiles(profile, folder_export_dir, reduced_NoP=True, profile_name=profile_name, isHL=False, file_format=file_format)
    return None

####################
## GUI DEFINITION ##
####################

window = tk.Tk()
window.title('SPlib - Screw Profile Library')
window.resizable(width=False, height=False)
photo = tk.PhotoImage(file = 'SPlib.png')
window.wm_iconphoto(False, photo)


# Definition FRAMES
frm_file = tk.Frame(master=window)
frm_btns = tk.Frame(master=window)
frm_geom = tk.Frame(master=window, relief=tk.RAISED, borderwidth=1)
frm_plot = tk.Frame(master=window, width=120, height=80)

frm_file.pack(fill=tk.X)
frm_btns.pack()
frm_geom.pack()
frm_plot.pack()


lbl_name = tk.Label(master=frm_btns, text='profile name:')
# ent_name = tk.Entry(master=frm_btns)
cmb_name = ttk.Combobox(master=frm_btns) #TODO: add Combobox

# lbl_filedir = tk.Label(master=frm_file, text='data file dir:')
ent_filedir = tk.Entry(master=frm_file, width=80)

# Definition BUTTONS
btn_open = tk.Button(master=frm_file, text='open data file', command=load_geom_data, width=20)
btn_plot = tk.Button(master=frm_btns, text='plot', command=lambda: plot_profile(canvas, ax))
btn_update = tk.Button(master=frm_btns, text='update', command=update_geom_data)
btn_export = tk.Button(master=frm_btns, text='export', command=export_profiles)
btn_save = tk.Button(master=frm_btns, text='save', command=save_profile)

btn_open.grid(row=1,column=1)
# lbl_filedir.grid(row=1,column=2)
ent_filedir.grid(row=1,column=2)
lbl_name.grid(row=1,column=1)
# ent_name.grid(row=1,column=2)
cmb_name.grid(row=1,column=2)
btn_update.grid(row=1,column=3)
btn_plot.grid(row=1,column=4)
btn_export.grid(row=1,column=5)
btn_save.grid(row=1,column=6)

# Definition LABLES
lbl_type = tk.Label(master=frm_geom, text='type')
lbl_D1 = tk.Label(master=frm_geom, text='D1 in mm')
lbl_D2 = tk.Label(master=frm_geom, text='D2 in mm')
lbl_a = tk.Label(master=frm_geom, text='a in mm')
lbl_z1 = tk.Label(master=frm_geom, text='z1')
lbl_z2 = tk.Label(master=frm_geom, text='z2')
lbl_phi1 = tk.Label(master=frm_geom, text='phi1 in °\n(SRM-A)')
lbl_phi2 = tk.Label(master=frm_geom, text='phi2 in °\n(SRM-A)')
lbl_taux = tk.Label(master=frm_geom, text='taux in µm\n(SRM-A)')
lbl_Db_Df = tk.Label(master=frm_geom, text='Db/Df\n(Quimby)')

# Definition ENTRIES
ent_type = tk.Entry(master=frm_geom, width=10)
ent_D1 = tk.Entry(master=frm_geom, width=10)
ent_D2 = tk.Entry(master=frm_geom, width=10)
ent_a = tk.Entry(master=frm_geom, width=10)
ent_z1 = tk.Entry(master=frm_geom, width=10)
ent_z2 = tk.Entry(master=frm_geom, width=10)
ent_phi1 = tk.Entry(master=frm_geom, width=10)
ent_phi2 = tk.Entry(master=frm_geom, width=10)
ent_taux = tk.Entry(master=frm_geom, width=10)
ent_Db_Df = tk.Entry(master=frm_geom, width=10)

lbl_type.grid(row=1,column=1)
lbl_D1.grid(row=1,column=2)
lbl_D2.grid(row=1,column=3)
lbl_a.grid(row=1,column=4)
lbl_z1.grid(row=1,column=5)
lbl_z2.grid(row=1,column=6)
lbl_phi1.grid(row=1,column=7)
lbl_phi2.grid(row=1,column=8)
lbl_taux.grid(row=1,column=9)
lbl_Db_Df.grid(row=1,column=10)

ent_type.grid(row=2,column=1)
ent_D1.grid(row=2,column=2)
ent_D2.grid(row=2,column=3)
ent_a.grid(row=2,column=4)
ent_z1.grid(row=2,column=5)
ent_z2.grid(row=2,column=6)
ent_phi1.grid(row=2,column=7)
ent_phi2.grid(row=2,column=8)
ent_taux.grid(row=2,column=9)
ent_Db_Df.grid(row=2,column=10)


# Definition EMBEDDED FIGURE
fig = Figure(figsize=(6, 4), dpi=100)
ax = fig.add_subplot(111)
canvas = FigureCanvasTkAgg(fig, master=frm_plot)  # A tk.DrawingArea.
toolbar = NavigationToolbar2Tk(canvas, frm_plot)
toolbar.update()
canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)


window.mainloop()