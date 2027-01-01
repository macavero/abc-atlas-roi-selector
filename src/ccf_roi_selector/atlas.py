import sys
from contextlib import redirect_stderr, nullcontext

import SimpleITK as sitk

from abc_atlas_access.abc_atlas_cache.abc_project_cache import AbcProjectCache

from ccf_roi_selector.paths import (
    get_bundled_root,
    get_user_data_root,
)


def load_atlas():

    # Select the cache location
    if getattr(sys, "frozen", False):
        data_root = get_user_data_root()
    else:
        data_root = get_bundled_root()

    cache_dir = data_root / "data" / "abc_atlas"
    cache_dir.mkdir(parents=True, exist_ok=True)

    # Redirect download progress to the application log
    # instead of displaying it in Voilà.
    if getattr(sys, "frozen", False) and sys.__stderr__ is not None:
        progress_output = redirect_stderr(sys.__stderr__)
    else:
        progress_output = nullcontext()

    with progress_output:

        # Connect to ABC Atlas cache
        abc_cache = AbcProjectCache.from_cache_dir(cache_dir)

        # Get CCF files
        template_file = abc_cache.get_file_path(
            directory="Allen-CCF-2020",
            file_name="average_template_25"
        )

        annotation_file = abc_cache.get_file_path(
            directory="Allen-CCF-2020",
            file_name="annotation_25"
        )

        # Load parcellation metadata
        parcellation_annotation = abc_cache.get_metadata_dataframe(
            directory="Allen-CCF-2020",
            file_name="parcellation_to_parcellation_term_membership"
        )

    # Read images
    template_image = sitk.ReadImage(template_file)
    annotation_image = sitk.ReadImage(annotation_file)

    # Convert to NumPy arrays
    template = sitk.GetArrayFromImage(template_image)
    annotation = sitk.GetArrayFromImage(annotation_image)

    return template, annotation, parcellation_annotation