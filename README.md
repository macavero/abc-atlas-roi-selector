<div align="center">
  <img src="assets/logo_selector.png" alt="CCF ROI Selector logo" width="150">

# CCF Atlas ROI Selector

**An interactive tool for anatomical region selection and ROI planning in the Allen Mouse Brain Common Coordinate Framework.**

Current Windows release: v1.0.1

[Download for Windows](https://github.com/macavero/ccf-atlas-roi-selector/releases/latest) · [Report an issue](https://github.com/macavero/ccf-atlas-roi-selector/issues)

</div>

## About

The CCF Atlas ROI Selector is a desktop application developed to support neuroscience research workflows that require identifying, visualizing, and organizing anatomical regions of interest (ROIs) in the mouse brain.

Built on the publicly available Allen Common Coordinate Framework (CCF), the tool allows users to explore coronal atlas plates, visualize multiple anatomical regions simultaneously, create custom masks, and save reusable ROI plans that can be shared with other users.

The application uses the Allen CCF 2020 average template, voxel-wise anatomical annotations, and parcellation metadata at a resolution of 25 µm.

## Features

- **Explore the atlas:** Navigate coronal brain sections and reference atlas plates interactively.
- **Select multiple ROIs:** Search for anatomical structures by acronym and assign custom colors to individual or combined regions.
- **Create and manage ROI plans:** Save, load, edit, and delete reusable selections.
- **Define custom regions:** Draw and curate anatomical masks across atlas plates using the dedicated Custom Region Editor.
- **Reuse custom masks:** Load previously saved custom regions in the ROI Selector and combine them with standard CCF regions.
- **Share your work:** Export and import ROI plans and custom masks as a ZIP archive.
- **Use without a Python installation:** The Windows release includes the required Python and Jupyter runtime.

## Getting started

### Option 1: Standalone Windows application (recommended)

1. Go to the [latest GitHub release](https://github.com/macavero/ccf-atlas-roi-selector/releases/latest).
2. Download the Windows application ZIP from the **Assets** section (not the automatically generated source-code ZIP).
3. Extract the entire ZIP file to a folder on your computer.
4. Open the extracted folder and double-click **CCF-ROI-Selector.exe**.
5. Select a tool from the graphical launcher.

> **Important:** Keep the executable and its accompanying files and folders together. Do not run the program directly from the ZIP or move the executable out of the extracted folder.

No separate installation of Python, Anaconda, or Jupyter is required for the packaged Windows application.

An internet connection is required on the first launch of an atlas tool to download the CCF data. This may take several minutes depending on the connection. Subsequent launches reuse the downloaded files when available.

The executable is currently unsigned, so Windows SmartScreen may display a warning. Verify that your download comes from this repository's official release page before running it. Follow your organization's software and security policies.

### Option 2: Run from source

This option is intended for users who want to inspect, modify, or develop the code. The supplied Conda environment uses Python 3.11.

Requirements: Git and Anaconda or Miniconda.

Open an Anaconda Prompt (Windows) or a terminal with Conda configured, then run:

```bash
git clone https://github.com/macavero/ccf-atlas-roi-selector.git
cd ccf-atlas-roi-selector
conda env create -f environment.yml
conda activate ccf_roi
python -m pip install -e .
python launcher.py
```

The environment file installs the project's dependencies using `requirements.txt`. The editable installation (`-e .`) makes the project's Python package importable while allowing changes to the local source code.

The launcher starts the Voilà-based interfaces in a local web browser. To run an interface directly instead, activate the environment and use one of the following commands from the repository root:

```bash
voila notebooks/multiple-roi-selector.ipynb
```

```bash
voila notebooks/custom-region-editor.ipynb
```

If Jupyter reports that the notebook's kernel is missing, register the environment as a kernel:

```bash
python -m ipykernel install --user --name ccf_roi --display-name "Python (ccf_roi)"
```

Direct notebook execution may also require selecting the corresponding kernel.

The bundled executable is intended for Windows. Running the graphical launcher on macOS or Linux has not been validated.

## How to use the application

### 1. ROI Selector

Select **Open ROI Selector** in the launcher.

1. Search for anatomical regions using their CCF acronyms.
2. Add the desired regions and choose their display colors.
3. Combine multiple anatomical regions into an ROI when needed.
4. Click **Load Selected Regions** to generate the color-coded atlas view.
5. Navigate the coronal plates to inspect the selected regions.
6. Save your configuration under a descriptive ROI plan name if you want to reuse it later.

Saved plans can be loaded, edited, or deleted without starting a new selection from scratch.

For example, a researcher can visualize the primary visual area (`VISp`) and dorsal striatum (`STRd`) in different colors, then save that configuration for future use.

### 2. Custom Region Editor

Select **Custom Region Editor** in the launcher when standard atlas structures are not sufficient for a particular research workflow.

The editor allows you to:

- Draw a custom region on coronal atlas plates.
- Curate a mask within the supported anatomical boundary.
- Save the resulting region under a unique name.
- Edit or delete an existing custom region.
- Reuse the saved region in the ROI Selector.

After saving a custom mask, use the refresh control for custom regions in the ROI Selector if available, or reopen the selector to update its list.

The repository includes a custom mask named `TH-Ant_MM`, defined within the thalamus (`TH`), as an example of a curated region. Custom masks are user-defined annotations, not official Allen CCF structures.

### 3. Share ROI plans and custom regions

From the launcher:

- **Export My Data:** Create a ZIP archive containing your saved plans, custom masks, and associated mask registry.
- **Import Data:** Load a previously exported ZIP on another computer running the application.

Existing files with the same names are preserved and skipped rather than overwritten. After importing, reopen the ROI Selector or refresh the custom-region list.

Only import data archives from trusted sources. The export is a backup of user-created ROI data, not a copy of the entire application or atlas cache.

## Data storage

ROI plans and custom masks are stored separately from the executable so that they persist between sessions and are not dependent on the extracted installation folder.

On Windows, open File Explorer and enter the following path in the address bar:

```text
%LOCALAPPDATA%\ABC-Atlas-ROI-Selector
```

The directory retains the original internal application name for compatibility.

| Path | Contents |
| --- | --- |
| `plans/` | Saved ROI plans (`.json`) |
| `data/custom_masks/` | Custom anatomical masks (`.npz`) |
| `config/custom_masks.json` | Custom-mask registry and metadata |
| `data/abc_atlas/` | Downloaded atlas cache (standalone Windows application) |
| `logs/` | Diagnostic logs from the packaged launcher |

When running from source, the atlas cache is instead located at `data/abc_atlas/` within the repository. User-created plans and masks still use the user-data directory.

### Manually managing saved files

The application's edit and delete controls are the preferred way to manage ROI data. If manual cleanup is necessary:

1. Export a backup of your data and close the application.
2. To delete a saved plan, remove only its corresponding JSON file from the user-data `plans/` directory.
3. To remove a custom region, remove the relevant entry from the user-data `config/custom_masks.json` and its corresponding NPZ file from `data/custom_masks/`. Preserve valid JSON formatting and avoid deleting masks used by plans you still need.
4. Reopen the application and verify the updated list.

Do not edit files in the packaged application's `_internal` directory. Bundled example files may be copied back into the user-data directory during initialization.

## Troubleshooting and known limitations

| Issue | Suggested action |
| --- | --- |
| Initial launch is slow or the atlas cannot load | Check your internet connection and allow time for the first atlas download. |
| Custom Region Editor fails during first initialization | Close and reopen the editor. This resolved the issue during testing, although its underlying cause is not yet confirmed. |
| Recently saved or imported custom regions are missing | Refresh the custom-region list or reopen the ROI Selector. |
| Browser interface is blank or widgets do not render correctly | Close the tool and launcher, restart the application, and confirm that all extracted files are still present. Check the diagnostic logs if the problem persists. |
| Windows warns about an unknown publisher | The executable is not currently digitally signed. Verify the download source and follow applicable security policies. |

The application has been developed for research visualization and planning. It does not replace expert anatomical review, and manually delineated masks should be validated before they are used in downstream analyses or experimental procedures.

Please report reproducible errors in [GitHub Issues](https://github.com/macavero/ccf-atlas-roi-selector/issues). Include the application version, operating system, a description of the steps that produced the issue, and relevant logs or screenshots (with any private information removed).

## Repository structure

```text
ccf-atlas-roi-selector/
├── assets/                            # Application logo and icon
├── config/                            # Bundled ROI configuration and mask registry
├── data/custom_masks/                 # Bundled custom anatomical masks
├── notebooks/
│   ├── multiple-roi-selector.ipynb    # ROI selection and visualization interface
│   └── custom-region-editor.ipynb     # Custom mask editor
├── plans/                             # ROI plan directory
├── src/ccf_roi_selector/
│   ├── __init__.py
│   ├── atlas.py                       # Atlas loading and caching
│   ├── paths.py                       # Persistent user-data paths
│   ├── plotting.py                    # Atlas and ROI visualization
│   ├── roi.py                         # Region and mask processing
│   └── sharing.py                     # ROI data import and export
├── launcher.py                        # Desktop graphical launcher
├── environment.yml                   # Conda environment
├── requirements.txt                  # Python dependencies
├── pyproject.toml                     # Python package configuration
└── ABC-Atlas-ROI-Selector.spec        # PyInstaller build configuration
```

## Technologies

Python · NumPy · Pandas · SimpleITK · Matplotlib · ipywidgets · Jupyter · Voilà · Tkinter · PyInstaller · Allen ABC Atlas Access

## Attribution and acknowledgments

**Developed by [Camila Vergara](https://github.com/macavero).**

This project uses publicly available data and resources from the Allen Institute, including:

- [Allen Brain Cell Atlas (ABC Atlas) data access documentation](https://alleninstitute.github.io/abc_atlas_access/intro.html)
- [Allen Mouse Brain Common Coordinate Framework](https://mouse.brain-map.org/)
- [ABC Atlas Access Python package](https://github.com/AllenInstitute/abc_atlas_access)

For scientific work using the Allen CCF, please acknowledge the original atlas resources and cite the relevant reference:

Wang, Q. et al. (2020). The Allen Mouse Brain Common Coordinate Framework: A 3D reference atlas. *Cell*, 181(4), 936–953.e20. [doi:10.1016/j.cell.2020.04.007](https://doi.org/10.1016/j.cell.2020.04.007)

AI-assisted tools were used during code development, debugging, and documentation. The project was designed, developed, and tested by Camila Vergara.

The application is maintained in this repository. The underlying atlas data and third-party dependencies remain subject to their respective terms and licenses.

Feedback and suggestions are welcome via [GitHub Issues](https://github.com/macavero/ccf-atlas-roi-selector/issues).
