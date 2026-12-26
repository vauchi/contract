# SPDX-FileCopyrightText: 2026 Mattia Egloff <mattia.egloff@pm.me>
#
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Contract tests for stable-tag provenance verification (private#807)."""

from pathlib import Path
import re
import unittest


CI_CONFIG = Path(__file__).parents[2] / ".gitlab-ci.yml"
TOP_LEVEL_KEY = re.compile(r"^[A-Za-z0-9_.:-]+:\s*(?:#.*)?$")


def job_section(name: str) -> str:
    lines = CI_CONFIG.read_text(encoding="utf-8").splitlines()
    start = lines.index(f"{name}:")
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if TOP_LEVEL_KEY.match(lines[index]):
            end = index
            break
    return "\n".join(lines[start:end])


class ReleaseVerifyContractTests(unittest.TestCase):
    def test_release_verify_job_runs_in_lint_stage_and_blocks(self) -> None:
        verify = job_section("release:verify")
        self.assertRegex(verify, r"(?m)^  stage: lint$")
        self.assertRegex(verify, r"(?m)^  needs: \[\]$")
        self.assertRegex(verify, r"(?m)^    GIT_DEPTH: 0$")
        self.assertNotRegex(verify, r"(?m)^  allow_failure:\s*true$")
        self.assertRegex(
            verify,
            r'(?m)^      if git merge-base --is-ancestor "\$CI_COMMIT_SHA" "origin/\$\{CI_DEFAULT_BRANCH\}"; then$',
        )
        self.assertRegex(
            verify, r"(?m)^    - if: \$CI_COMMIT_TAG =~ /\^v\\d\+\\\.\\d\+\\\.\\d\+\$/$"
        )

    def test_publish_jobs_require_release_verify(self) -> None:
        for job_name in ("publish:csharp", "publish:kotlin"):
            with self.subTest(job=job_name):
                section = job_section(job_name)
                self.assertRegex(
                    section,
                    r'(?m)^  needs: \[[^\]]*["\']release:verify["\'][^\]]*\](?:\s*#.*)?$|^    - (?:job: )?release:verify$',
                    f"{job_name} must depend on release:verify",
                )

    def test_contract_test_runs_in_ci_on_ci_changes(self) -> None:
        checker = job_section("check:schema-breaking")
        self.assertRegex(checker, r"(?m)^    - python3 ci/tests/release-verify\.test\.py$")
        self.assertRegex(checker, r"(?m)^        - ci/tests/release-verify\.test\.py$")


if __name__ == "__main__":
    unittest.main()
