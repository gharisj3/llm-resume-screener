from resume_screener.cli import main


def test_cli_validate_jd(capsys) -> None:
    code = main(["validate-jd", "--job", "examples/job_description.txt"])

    captured = capsys.readouterr()
    assert code == 0
    assert "Job description is readable" in captured.out


def test_cli_dry_run_outputs_json(capsys) -> None:
    code = main(
        ["screen", "--job", "examples/job_description.txt", "--resume", "unused.pdf", "--dry-run"]
    )

    captured = capsys.readouterr()
    assert code == 0
    assert "candidate_score" in captured.out
