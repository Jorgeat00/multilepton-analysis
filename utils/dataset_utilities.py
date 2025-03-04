from CMGRDF import MCSample, DataSample, Data, Process, NormUncertainty
from utils.auxiliars import color_msg
import os

def get_norm_uncertainties( eras, proc ):
    """ List of uncertainties and to which dataset they affect """
    
    # List of uncertainties to be included in all processes
    commonUncertainties = [
        NormUncertainty( "CMS_luminosity_2022", 1.014, eras = eras )
    ]
    
    return commonUncertainties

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

def make_single_mc_sample( fileName, input_source, input_xsec, input_eras, input_hooks, is_signal = False ):
    """
    This function creates a single MCSample object.
    """

    sample = MCSample(
        name = fileName,
        source = input_source,
        xsec = input_xsec,
        eras = input_eras,
        hooks = input_hooks,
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
        hooks = _file[2]


        for era in eras:
            color_msg( f"Including MC sample: {fileName} (xsec : {xsec}, fileIn = {mcpath}/{era}/{fileName}*.root)", color = "none", indentlevel = 1)

            single_mc = make_single_mc_sample(
                fileName = fileName,
                input_source = make_source_str( fileName, era, False, mcpath ),
                input_eras = [ era ],
                input_xsec = xsec,
                input_hooks = hooks,
                is_signal = is_signal,
            )

            samples.append( single_mc )

    return samples

def get_cmgrdf_processes( eras, files, mcpath, datapath, run_unc ):
    """
    `get_cmgrdf_process`: this function is used to:
        - Read a list of input metadata that contains information
          about the samples.
        - Create CMGRDF DataSample objects and processes for DATA samples.
        - Create CMGRDF MCSample objects and processes for MC samples.

    """

    data_samples = []
    mc_processes = []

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

            color_msg( f"Preparing process {procName}", color = "green", indentlevel = 0)


            # If the file is mc, call the make_mc_proc --> (read this function)
            mc_samples = make_mc_proc( _file_metadata["files"], eras, _file_metadata["is_signal"],  mcpath )

            if run_unc: 
                norm_uncertainties = get_norm_uncertainties( eras, procName ) 
                for norm_unc in norm_uncertainties:
                    value_print = f"{norm_unc.value}" if not isinstance(norm_unc.value, tuple) else f"({norm_unc.value[0]}, {norm_unc.value[1]})"
                    color_msg( f"Adding normalization uncertainty: {norm_unc.name} = {norm_unc.value}", color = "none", indentlevel = 2)
                proc = Process(
                    name = procName,
                    samples = mc_samples,
                    fillColor = color,
                    normUncertainty = norm_uncertainties
                )
            else:
                proc = Process(
                    name = procName,
                    samples = mc_samples,
                    fillColor = color,
                    lineStyle = 0
                )

            mc_processes.append( proc )

    data_processes = [ Data( data_samples ) ]
    
    return data_processes + mc_processes