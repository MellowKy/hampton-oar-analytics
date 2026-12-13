from university_analytics.pull_ipeds import COMPONENTS, file_stem


def test_all_engine_components_present():
    assert set(COMPONENTS) == {
        "directory",
        "enrollment",
        "completions",
        "admissions",
        "financial_aid",
        "finance",
        "graduation_rates",
    }


def test_file_stems_2023():
    assert file_stem("directory", 2023) == "HD2023"
    assert file_stem("enrollment", 2023) == "EF2023A"
    assert file_stem("completions", 2023) == "C2023_A"
    assert file_stem("admissions", 2023) == "ADM2023"
    assert file_stem("financial_aid", 2023) == "SFA2223"
    assert file_stem("finance", 2023) == "F2223_F1A"
    assert file_stem("graduation_rates", 2023) == "GR2023"
