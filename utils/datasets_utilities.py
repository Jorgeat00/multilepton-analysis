"""
Datasets (based on WZ analysis)
--------------------------------------------------------------
This code builds a series of functions that are useful to read input
ROOT files for both Data and MC. 

The code can be easily debugged by just doing:
python3 datasets.py

from within the folder in which it is contained (and of course, one
needs to load the CMGRDF environment beforehand.)


The order in which you should be reading this code is:

  1. L236 (or approx, might change if we write and don't update this line :D ) 
  2. function `get_cmgrdf_processes`
  3. Continue following that thread until the code finishes doing stuff.
"""

# You should start reading the code from the part where it says:
# if __name__ == "__main__" 
#
# When executed, the code will be executed starting in that line
# see more about this here: https://www.freecodecamp.org/news/whats-in-a-python-s-name-506262fe61e8/

import os
import ROOT

# Import the MCSample and DataSample classes from CMGRDF
from CMGRDF import MCSample, DataSample, Data, Process

def color_msg(msg, color = "none", indentlevel=0):
    """ Prints a message with ANSI coding so it can be printout with colors """
    codes = {
        "none" : "0m",
        "green" : "1;32m",
        "red" : "1;31m",
        "blue" : "1;34m",
        "yellow" : "1;33m"
    }

    if indentlevel == 0: indentSymbol=">> "
    if indentlevel == 1: indentSymbol="+ "
    if indentlevel >= 2: indentSymbol="* "

    indent = indentlevel*" " + indentSymbol
    print("\033[%s%s%s \033[0m"%(codes[color], indent, msg))
    return

def make_source_str( filename, year, isData = True, path = "." ):
    """ 
    Return the path of the samples that are going to be considered for either a DataSample or MCSample. 
    """
    return os.path.join( path, year, filename + "*.root" )

def make_single_data_sample( fileName, input_source, input_eras, input_subera, input_suffix = "" ):
    """
    This function creates a single DataSample object. 
    """
    sample = DataSample( 
        name = fileName,
        samples = input_source,
        eras = input_eras,
        subera = input_subera,
        suffix = input_suffix 
    )
    return sample

def make_single_mc_sample( fileName, input_source, input_xsec, input_eras, is_signal = False ):
    """
    This function creates a single MCSample object.
    """
    
    sample = MCSample(
        name = fileName,
        source = input_source,
        xsec = input_xsec,
        eras = input_eras,
        genSumWeightName="genEventSumw",
        signal = is_signal
    )
    return sample

def make_data_proc( data_files, eras, datapath ):
    """ 
    This function creates a DataSample object.
    """
    
    samples = []
    for _file in data_files:
    
        fileName = _file[0]
        era      = _file[1]
        subera   = _file[2]
        
        if era not in eras: continue

        color_msg( f"Including Data sample: {fileName} (era : {era}, fileIn = {datapath}/{era}/{fileName}*.root)", color = "none", indentlevel = 1)

        # Make a Single DataSample
        single_data = make_single_data_sample(
            fileName = fileName,
            input_source = make_source_str( fileName, era, True, datapath ),
            input_eras = [ era ],
            input_subera = [ subera ]
        ) 
        samples.append( single_data )
        
    return samples

def make_mc_proc( mc_files, eras, is_signal, mcpath ):
    """ 
    This function creates a MCSample object.
    """
    
    samples = []
    for _file in mc_files:
            
        fileName = _file[0]
        xsec = _file[1]
        
        
        for era in eras:
            color_msg( f"Including MC sample: {fileName} (xsec : {xsec}, fileIn = {mcpath}/{era}/{fileName}*.root)", color = "none", indentlevel = 1)
            
            single_mc = make_single_mc_sample(
                fileName = fileName,
                input_source = make_source_str( fileName, era, False, mcpath ),
                input_eras = [ era ],
                input_xsec = xsec,
                is_signal = is_signal,
            )
            
            samples.append( single_mc )
            
    return samples

def get_cmgrdf_processes( eras, files, mcpath, datapath ):
    """
    `get_cmgrdf_process`: this function is used to:
        - Read a list of input metadata that contains information
          about the samples.
        - Create CMGRDF DataSample objects and processes for DATA samples.
        - Create CMGRDF MCSample objects and processes for MC samples.

    """
    
    data_samples = []        
    mc_processes = []
    
    # Iterate over all metadata (this is equivalent to iterate over the list below)
    # 
    # list_of_processes = [
    #    First iteration ---> { "procName" : "EGamma_Run2022C", "files" : [ ("EGamma_Run2022C", "2022", "C") ] , "is_data" : True  },   
    #    Second iteration ---> { "procName" : "DY", "files" : [ ("DYto2L_2Jets_MLL_50", 6345.99), ( "DYto2L_2Jets_MLL_10to50", 19982.5 ) ], "is_data" : False, "is_signal" : False, "color" : ROOT.TColor.GetColor(131,45,182) }   
    # ]
    # This is the same list defined in the first part of the code.
    
    for _file_metadata in files:
        
        isData = _file_metadata["is_data"]
        
        
        if isData: 
            # If the file is data, call the make_data_proc --> (read this function)
            if _file_metadata["files"][0][1] not in eras: continue # Skip if not pertaining to the selected era

            color_msg( f"Preparing process Data", color = "green", indentlevel = 0)
            data_samples += make_data_proc( _file_metadata["files"], eras, datapath )
        else:
            
            procName  = _file_metadata["procName"]
            color     = _file_metadata["color"]
            norm      = _file_metadata["norm"]
            
            color_msg( f"Preparing process {procName}", color = "green", indentlevel = 0)
            
            
            # If the file is mc, call the make_mc_proc --> (read this function)
            mc_samples = make_mc_proc( _file_metadata["files"], eras, _file_metadata["is_signal"], norm, mcpath ) 
            
            proc = Process(
                name = procName,
                samples = mc_samples,
                fillColor = color,
                lineStyle = 0
            )
            
            mc_processes.append( proc )
        
    
    data_processes = [ Data( data_samples ) ]
    return data_processes + mc_processes 


# The code starts here
if __name__ == "__main__":
    # These two paths define where the MC and Data samples are read from.
    # This is analysis dependent
    mcpath = "/lustrefs/hdd_pool_dir/nanoAODv12/wz-run3/trees_v5/mc"
    datapath = "/lustrefs/hdd_pool_dir/nanoAODv12/wz-run3/trees_v5/data"
    # Let's load some example files
    list_of_processes = [
    
        # Data
        { "procName" : "EGamma_Run2022C", "files" : [ ("EGamma_Run2022C", "2022", "C") ] , "is_data" : True  },   
            
        # MC
        { "procName" : "DY", "files" : [ ("DYto2L_2Jets_MLL_50", 6345.99), ( "DYto2L_2Jets_MLL_10to50", 19982.5 ) ], "is_data" : False, "is_signal" : False, "color" : ROOT.TColor.GetColor(131,45,182) }   
    ]
    
    get_cmgrdf_processes( ["2022"], list_of_processes, mcpath, datapath )
