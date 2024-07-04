from prompt_toolkit import prompt
from pathlib import Path


import core
import core.profile_io as io


input_file = Path(core.__file__).parent.parent.joinpath('data').joinpath('profile_data.csv')
results_filepath = str(Path(core.__file__).parent.parent.joinpath('results'))

if __name__ == '__main__':

    file_dir = prompt('Folderpath of geometry data file: ', default=input_file)
    # file_name = prompt('File name of geometry parameter file (CSV): ', default='profile_data.CSV')
    strName = prompt('Name of specific geometry: ', default='SRM46')

    profile_data = io.read_profile_data(file_dir=Path(file_dir), profile_name=strName)
    profile = io.generate_profiles(profile_data)

    folder_export_dir = Path(prompt('Folderpath for results: ', default=results_filepath))

    for file_format in ['txt', 'dat', 'sldcrv']:
        io.export_profiles(profile, folder_export_dir, reduced_NoP=False, profile_name=strName, isHL=True, file_format=file_format)
        io.export_profiles(profile, folder_export_dir, reduced_NoP=True, profile_name=strName, isHL=True, file_format=file_format)
        io.export_profiles(profile, folder_export_dir, reduced_NoP=False, profile_name=strName, isHL=False, file_format=file_format)
        io.export_profiles(profile, folder_export_dir, reduced_NoP=True, profile_name=strName, isHL=False, file_format=file_format)
