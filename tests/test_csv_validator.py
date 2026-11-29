import pandas as pd
from src.csv_validator import schema_validator,rules_validator,load_csv
import pytest

@pytest.mark.schema
def test_schema_validator_passes_when_all_columns_present(valid_df, sample_rules):
    actual = schema_validator(valid_df, sample_rules["required_columns"])
    assert actual["Status"] is True 
    assert actual["missing_columns_list"] == []

@pytest.mark.schema
def test_schema_validator_flags_missing_columns(sample_rules):
    df= pd.DataFrame({"respondent_id":[1,2,3]})
    actual = schema_validator(df,sample_rules["required_columns"])
    assert actual["Status"] is False 
    assert actual["missing_columns_list"] == ["age", "region"]

@pytest.mark.rules
def test_rules_validator_passes_on_valid_data(sample_rules, valid_df):
    schema_payload = schema_validator(valid_df, sample_rules["required_columns"])  
    actual=rules_validator(sample_rules,valid_df,schema_payload)
    assert actual["passed"] is True
    assert actual["failed_record_count"] == 0
    assert actual["failed_records_list"] == []

@pytest.mark.rules
@pytest.mark.parametrize("test_age,expected_result",[(18,True),(17,False),(100,True),(101,False)])
def test_rules_validator_age_boundaries(sample_rules,valid_df,test_age,expected_result):
    valid_df.loc[0,"age"]=test_age
    schema_payload=schema_validator(valid_df,sample_rules["required_columns"])
    actual=rules_validator(sample_rules,valid_df,schema_payload)
    assert actual["passed"] is expected_result

@pytest.mark.rules
@pytest.mark.parametrize("test_region,expected_passed,expected_count",[("Northh",False,1),("Central",False,1),("",False,1),("north",False,1)])
def test_rules_validator_region_check(sample_rules,valid_df,test_region,expected_passed,expected_count):
    valid_df.loc[0,"region"]=test_region
    schema_payload=schema_validator(valid_df,sample_rules["required_columns"])
    actual=rules_validator(sample_rules,valid_df,schema_payload)
    assert actual["passed"] is expected_passed
    assert actual["failed_record_count"] == expected_count


def test_load_csv_raises_file_not_found_for_missing_path():
    with pytest.raises(FileNotFoundError):
        load_csv("data/nonexistent_file.csv")
    
    
