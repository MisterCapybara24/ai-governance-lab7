import shutil
from pathlib import Path
import pytest
from scripts.check_governance import validate

def test_actual_documents():
    validate()

@pytest.mark.parametrize('name', ['risk-register.csv', 'ai-governance-policy.md'])
def test_missing_document_fails(tmp_path, name):
    shutil.copytree('governance', tmp_path / 'governance')
    (tmp_path / 'governance' / name).unlink()
    with pytest.raises(FileNotFoundError):
        validate(tmp_path)

def test_empty_policy_fails(tmp_path):
    shutil.copytree('governance', tmp_path / 'governance')
    (tmp_path / 'governance/ai-governance-policy.md').write_text('empty')
    with pytest.raises(ValueError):
        validate(tmp_path)
