from evaluation.prepare_fleurs import available_configs, split_parquet_files


def test_fleurs_parquet_config_and_split_discovery():
    files = [
        "fa_ir/train-00000-of-00001.parquet",
        "fa_ir/validation-00000-of-00001.parquet",
        "fa_ir/test-00000-of-00001.parquet",
        "en_us/test-00000-of-00001.parquet",
        "all/test-00000-of-00001.parquet",
        "README.md",
    ]

    assert available_configs(files) == ["en_us", "fa_ir"]
    assert split_parquet_files(files, "fa_ir", "test") == [
        "fa_ir/test-00000-of-00001.parquet"
    ]
