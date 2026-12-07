% setup_paths.m - run once per MATLAB session from the ESS_Project_v2 folder
root = fileparts(mfilename('fullpath'));
addpath(fullfile(root,'01_model'), fullfile(root,'02_scripts','matlab'), ...
        fullfile(root,'03_data','drive_profiles'), fullfile(root,'03_data','simulink_exports'));
cd(fullfile(root,'01_model'));   % model + +P45B_98S30P_Library package live here; Signal Editor finds EV_DriveProfiles.mat on the path
fprintf('ESS v2 paths set. Working folder: %s\n', pwd);
