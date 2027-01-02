"""The files that runs, judges and gradings left behind are the bytes that were made.

Other tests hold these files against each other: a record against its question file, a
sheet against its records, a report against what a command writes from them. That holds
whatever a report counts, and not every value. In a record of the first evaluation a time,
a count of characters and the model that a response named could be typed over, and in its
pre-registration a sentence of Section 4, and every test passed (found in the review of
the whole repository on 2026-12-01). The second evaluation holds its files by their
SHA-256 (tests/test_archives_runs.py, tests/test_archives_results.py). This does so for
every file under results/ and eval_data/, those of the second evaluation and of the
survey once more.

A folder of records has one digest: the SHA-256 of the lines "<file name> <SHA-256>",
one for each record in the order of the names, as tests/test_archives_runs.py makes it.

None of these files is made again or mended. Should one have to change, the README of its
folder says why, and its digest changes here in the same commit.
"""

import hashlib
import subprocess
from pathlib import Path

import pytest

from hepph_paper_miner.agent.origin import file_digest

ROOT = Path(__file__).parent.parent

# The texts under the two folders that are still written on. A README can be mended. A
# pre-registration gets deviations: what stands above them is held, of the first below, of
# the second in tests/test_archives_plan.py and of the third in tests/test_fields_plan.py. A
# README that begins with a plan gets what came back, and the test of that plan holds the
# plan. The plan of the marks ends with what came later (tests/test_marks_plan.py). The notes
# on the questions grow.
WRITTEN_ON = {
    "eval_data/MARKS_PLAN.md",
    "eval_data/PREREGISTRATION.md",
    "eval_data/PREREGISTRATION_2.md",
    "eval_data/PREREGISTRATION_3.md",
    "eval_data/QUESTION_NOTES.md",
    "results/README.md",
    "results/archives/README.md",
    "results/fields/README.md",
    "results/runs/asking-again/README.md",
    "results/runs/dev/README.md",
    "results/runs/limits-mended/README.md",
    "results/runs/more-sections/README.md",
    "results/runs/regress/README.md",
    "results/survey/README.md",
    "results/survey-2/README.md",
}

# Folder: how many records it holds, and their digest.
RECORDS = {
    "results/runs/archives": (
        84,
        "fa728f7f8801c77af30fc22d4ddd6bb4da3d6350e4f6e42ffd33334a1718916d",
    ),
    "results/runs/archives-rehearsal": (
        14,
        "f5cceed1378a03fd4ef8657fa5e568e30a85a004a7ffe9b531a312099bf29f4f",
    ),
    "results/runs/asking-again": (
        2,
        "69ff48a757d5191e305811a2d724d2a9d9bcb0ddbb98e16a07ef16d3b1ffe764",
    ),
    "results/runs/asking-again/dev-after": (
        32,
        "a7025e34baf4ad298ebe4e33309592879f26c3768ffc250be47927623c44f23f",
    ),
    "results/runs/dev/diag-1": (
        12,
        "c32ba712827632dace9219bbf11df2e6170176e5e9c74b72700a6072b565fea4",
    ),
    "results/runs/dev/diag-2": (
        12,
        "f93fbda34ecd7cdde47c01cb750ca1304f2f2b4e54c734ce668a9664cc1d2e87",
    ),
    "results/runs/dev/diag-3-text": (
        30,
        "b8cb49e28909bb90eba457ed346281dc130f79ddb2e17d3374f52743684c7ef6",
    ),
    "results/runs/dev/diag-3-tool": (
        30,
        "b26b2ef6dcf532385accdc5d37f618159b42952104be2b6f147cbc3d8978a316",
    ),
    "results/runs/dev/first-run": (
        2,
        "a77cac201a980e4913ebe7381c0e09047a2cecb8595e0f027cce35a800b4676d",
    ),
    "results/runs/dev/pilot-1": (
        8,
        "331b85d718aeb2850b6874a52154f243c00a3e4fb72004e64fca34afd5d1ed02",
    ),
    "results/runs/dev/pilot-2": (
        8,
        "efa815174341de0dcc71b382aefabf7ea4c1ffbb9cc19f7514ac76cf95860c4c",
    ),
    "results/runs/eval": (
        120,
        "0114353fee21848760fd8fe12989417f58b77153d36bd043530c44f241af17d4",
    ),
    "results/runs/fields": (
        62,
        "72066283f518aac2a69688c8f3f5b51805aab1c8ee17a4f439ab7a043a3ca580",
    ),
    "results/runs/fields-rehearsal": (
        7,
        "f9342539b47ec71805176615b62e3f9a83a8edcb774108648601b2375517724a",
    ),
    "results/runs/limits-mended": (
        1,
        "734395725bd540c7ef153d7703a66a133f1fabe3efa3f98bb368dcf8f87fb067",
    ),
    "results/runs/limits-mended/dev-after": (
        30,
        "e5e92306ea02a90df92a52bbcd994574d71b1533f246861fc42a1bf8b2b35b98",
    ),
    "results/runs/more-sections": (
        3,
        "46dd7977f75f18729f42c346a0055288d7fa34ed08154a412aff0268601d01c7",
    ),
    "results/runs/more-sections/dev-after": (
        30,
        "20d04b1c7e067d37adfa5dc7bc4ec29f2fcdfd1595547bade0b7b1a3c81e6e8d",
    ),
    "results/runs/more-sections/sections-after": (
        36,
        "1a6d1a2e3340015a4763fcd4f29ab9d5de5afe13b30c983e247b82ea9097b5e8",
    ),
    "results/runs/more-sections/sections-before": (
        36,
        "341a1528793bb5bcddb97438e779456a6c88e31688335df991809e39c95ad347",
    ),
    "results/runs/regress": (
        1,
        "5e25ee30ac28af2a499e28b8307e95007bdc88c05d69a421c40f9111af54f467",
    ),
    "results/runs/regress/dev-after": (
        30,
        "e0bc02e24d4ae3786ede55fb023b45bdba432ea22f9455272f09b7649850aa18",
    ),
    "results/runs/regress/dev02-after": (
        20,
        "e68bc0a71770fbab51a03deb006bd0d2e0529c902a31637645df8ffc16ccbf39",
    ),
    "results/runs/regress/dev02-before": (
        20,
        "5d04232c85cf52366756a25494b2835eafe9441a8f01a7f0f8cb32e2b678c4bc",
    ),
    "results/runs/regress/target-after": (
        18,
        "268fa62498698d2d5aeb8fdd0398ebbeb9681fd54f0d1f6cff55f2a9087c8ef5",
    ),
    "results/runs/regress/target-before": (
        24,
        "c266dc8374c1c0186498dc3577568c69e0684b8b5c505d56778aaa693bf5c681",
    ),
}

# Every other file, with its SHA-256.
FILES = {
    "eval_data/archives_plan.json": (
        "fdd8388ed4939257bf2d5ace2fd05bbd0874114396a612f0d58dd91655721906"
    ),
    "eval_data/fields_plan.json": (
        "92c2cb6c8c88b3652171f38a9fc47e956074132791892c9fa9684af643ad4b1e"
    ),
    "eval_data/fields_rehearsal_plan.json": (
        "2bd076434389132e309ba897ca818b553df218ce66ce5461e92483a9f0e5394b"
    ),
    "eval_data/judge_controls_dev.csv": (
        "99f5ea75fa545eb3c2626c5956a0ec258c48f13eb020aa057fc85de13b004cdd"
    ),
    "eval_data/judge_controls_eval.csv": (
        "dcb047f6f0b675bdde502c83ad1b86cdbb02848babd1a1ea7fe9d7e4350c65d4"
    ),
    "eval_data/questions_archives.jsonl": (
        "09ead4c927a6a0edd13ba8d9d05440ddd7e2b9ebdc3930da949efb3e1002110c"
    ),
    "eval_data/questions_dev.jsonl": (
        "3f337a84c90860e8dcdab7879e8ad8bd52f033320fb8baf2871016469e495926"
    ),
    "eval_data/questions_eval.jsonl": (
        "67f83aa79c513843d7c105e20a788979783683e70aeaaca5157896bb2dc98281"
    ),
    "eval_data/questions_fields.jsonl": (
        "90be0b137c4bc1aaec345334bd476bca37bd9b531a9356a176a30e8a6fef564f"
    ),
    "eval_data/questions_fields_rehearsal.jsonl": (
        "a42a46d8a59f86af15784704a129bd2e0150e12e6417106669ae8142695fecff"
    ),
    "eval_data/questions_rehearsal.jsonl": (
        "8007581ee1aa0d47b47e7bfe1149fa8161a6d6ba16526d3f357b9b56f68141f8"
    ),
    "eval_data/questions_sections_parser4.jsonl": (
        "f60ee6da61f4e9ec7034c2c9d996ac7db6197b82b3721dc8752ca5dd90f7fda0"
    ),
    "eval_data/questions_sections_parser5.jsonl": (
        "717f1709c7a34b8775667a299ab123f87d370f07de11059d65fc5a31130a1076"
    ),
    "eval_data/questions_target.jsonl": (
        "63e37b9575d564b74489558aed618374f993731d767c9f47890a2db57afaba94"
    ),
    "eval_data/survey_plan.json": (
        "64cedd39dc4b2901cea3b4dc310a0eff264be2ccf151897e1b7af08ef751a95b"
    ),
    "eval_data/survey_plan_2.json": (
        "26a717ed29d409ffe70c167d0726b7faf5def744638b19e6d373d2c70c085bbc"
    ),
    "eval_data/target_papers.txt": (
        "c3313f35c181bfc19e70c2c01a8e80e156781c888583c4109f51ac9510d567cd"
    ),
    "results/archives/answers-key.csv": (
        "d003c29a66e0d8746db06c1ae7b8362ab70a86522b78c2d4866882bda1c8ac01"
    ),
    "results/archives/answers.csv": (
        "be864586a1efea09eec6b68458567d709af6238c7b30b71cd55dc8d687a246d0"
    ),
    "results/archives/candidates.jsonl": (
        "753996728d8a6c656ba7abc62bbc6b9cb9697546ab5ffdfde2a3f1917af8d8c3"
    ),
    "results/archives/hand-key.csv": (
        "dc96e23f7ae15facd33b87b171348fc68e7c13e478a8ce0bd58b88aa80162937"
    ),
    "results/archives/hand.csv": "a8193c1310fcdfee8b4a15ec857ba52b262588bed7d981c27ae913a4594c2609",
    "results/archives/judge.jsonl": (
        "458322f3af3eee2a3409a37e8459968e69a5ac1c81d94e8d8a01c88f2fe0fe17"
    ),
    "results/archives/outcomes.jsonl": (
        "6bcb8032fa491b9d70f97a49fbd32cccbbb2af946f1271d38dd97180242717de"
    ),
    "results/archives/places.jsonl": (
        "31086c8a7c4e9c0bf8405378bf37334f449029fc6b1b8c5a4e1216e791940f2c"
    ),
    "results/archives/rehearsal-candidates-first-try.jsonl": (
        "2ab99afea91e863f05772d1170d81d789a33383cef839c5847331d5929902b63"
    ),
    "results/archives/rehearsal-candidates.jsonl": (
        "bab1a93818682851973a68803e17eff30dcf7268b2f4c39acd34574aa78a37c3"
    ),
    "results/archives/rehearsal/answers-key.csv": (
        "21b7ab22c28972535a81c6628abfe3361c7ecaf589a2a5fe9f922ec8d3be870c"
    ),
    "results/archives/rehearsal/answers.csv": (
        "b10bc65d4491151a8d57710e2acbfda6b9e3cb9e9b9e02ee52fb0e949df8e4b8"
    ),
    "results/archives/rehearsal/hand-key.csv": (
        "25a08b57741d23022df68dea15abef56bcc20a69ac72c1ae873fa930927365f4"
    ),
    "results/archives/rehearsal/hand.csv": (
        "970442d51eb935bd94e67520a787a80d8eabe1de583fbbc3af4c184960df5925"
    ),
    "results/archives/rehearsal/judge.jsonl": (
        "7a54e123c6a66aa758ac0d4951659c97bd32f8b849dd480111f8a6b78ace7eb1"
    ),
    "results/archives/rehearsal/report.md": (
        "fa2a7dca388812a712526e8d347d4b869e4cd435e7dd30f374e1d6dc6281f8a7"
    ),
    "results/archives/report.md": (
        "364b5390d116cb8903f6500f978690c8ca773c2e3aee911959dc320b73280ad0"
    ),
    "results/archives/review.jsonl": (
        "7993fc9bd070aef59e3135c1e819623f69547d4fd701afa1cdcdab375f2d9351"
    ),
    "results/archives/sample.jsonl": (
        "563cd02a19808ea22d76007057efbccabb296c80e007ebc4acc943a9f67c49fd"
    ),
    "results/grading-key.csv": "d0fd79dbc67b08910ef896983ac44bb46d8804a324b8289fd36f84741cc0f787",
    "results/grading.csv": "01b40c17ca6a331c3f0acf3d16188004770c5d14c4d202549b2ddcef06a6f799",
    "results/judge/dev-j1.jsonl": (
        "f9f0d9d5e860134b154530d24847af9eef8b4da6a442ccf52bc396250078c88f"
    ),
    "results/judge/dev-j2.jsonl": (
        "8612793a0fc192878318c96f822a57d3542c23abe996d423876ef9ffcee07502"
    ),
    "results/judge/dev-sheet-key.csv": (
        "e1a598a52b835c047ae4a16535be13a570265b3809a287cac0cd18d7fc44b179"
    ),
    "results/judge/dev-sheet.csv": (
        "e5d4fd2d239f68ea7b5ebb5b1611854250c22c018e7127951bdcc35f0af33e76"
    ),
    "results/judge/eval-j2.jsonl": (
        "4eb335a32f8fe755e1640c567975aa3780e390de13fb90903f8df7b56808de3d"
    ),
    "results/judge/report.md": "43183fbff22382d62e74ca35bdd723e27f509e62c50163785778805f47e96e9c",
    "results/report.md": "883b7113da232a9da5813d34df09a4c365d3eddf1f025dcff53529f5e0608d82",
    "results/runs/asking-again/dev-key.csv": (
        "415eef57d4fd166787a1930883ad7659ab252fcdf397962c11bcc9924e025731"
    ),
    "results/runs/asking-again/dev-sheet.csv": (
        "9e7f87eaf3195e238ca272e59b4c76734a2d77b181c0122d01a03e724ceb5067"
    ),
    "results/runs/asking-again/regress-dev.md": (
        "7bee7e836ec8fbbf9e86ad2270b0f537ac96a3b29aee5e492cded4592430cab4"
    ),
    "results/runs/asking-again/replay-dev-02-key.csv": (
        "31d42522af34918f51dfd78ab210459217c9cdc5b2a9bac40098ef009e16f370"
    ),
    "results/runs/asking-again/replay-dev-02-sheet.csv": (
        "ecf54a3f0fe692033718a2e6ac4cb89c9aff0cbe36f6330d0a0f03cabf58c8ca"
    ),
    "results/runs/limits-mended/dev-key.csv": (
        "607ffda152679e2534a43bdb19f005dc340e1622e8c5247b2772d4dbf14b76f3"
    ),
    "results/runs/limits-mended/dev-sheet.csv": (
        "1280d16e8f645cb0977f821805060f1e00c42ec5ac5c391d7e7f7aaae0bcd0b7"
    ),
    "results/runs/limits-mended/regress-dev.md": (
        "9956f61a3a45e65a14464dcdcdffa3e0cc929f23a23e292b6b03d2fb7c346ce8"
    ),
    "results/runs/more-sections/dev-key.csv": (
        "4c1dfe50766051fe56cd6c805ec4ca1352185f852858760bc86c366bfa1f6344"
    ),
    "results/runs/more-sections/dev-sheet.csv": (
        "78ff1840cc67fc159b0bc83eb7e10799f7d50fdf2c16540d8719fc25e6f25ece"
    ),
    "results/runs/more-sections/regress-dev.md": (
        "0394dea9d73da9a495a1b49fa8beec728a87df605abf262bb41fe9c469d14159"
    ),
    "results/runs/more-sections/sections-after-key.csv": (
        "13a323e58bb515192f570f6333c27144712989c131b543eacbddcaba9f4e9856"
    ),
    "results/runs/more-sections/sections-after-report.md": (
        "87406d5a5c2249427a83027ba17d299d56e014c6c7cddff1c0e4cf076a5f2d11"
    ),
    "results/runs/more-sections/sections-after-sheet.csv": (
        "6e326898b8a0f7141bd2c9d6eaf8ecf183c47e827987eca335be564678b6c651"
    ),
    "results/runs/more-sections/sections-before-key.csv": (
        "c376ff797aba2bf28ab7f0f157eed5a40ba462b2acadba6656930543de07936e"
    ),
    "results/runs/more-sections/sections-before-report.md": (
        "c8c1e869c2c12a6a44d0beb117a2dad2fc6df24c72f107be68652e98a1934a34"
    ),
    "results/runs/more-sections/sections-before-sheet.csv": (
        "61b94be05c2251517c27a20d7cc650d18b275bea40ba661d03ff34ab5c556a83"
    ),
    "results/runs/regress/regress-dev-key.csv": (
        "3994ba21aaed3d0a78e880ae1ece581cdea456917d9a020d666e18752821d52b"
    ),
    "results/runs/regress/regress-dev-sheet.csv": (
        "6a259307a400190cd8e6d31613d24a2af1259c77b2157a5639c6721fd22daf3c"
    ),
    "results/runs/regress/regress-dev.md": (
        "66a57a5df426d1e1a247045ccc65aafe2e521195068797dfc3d49ab5be92058e"
    ),
    "results/runs/regress/regress-target.md": (
        "0255bdf763d2e59dc1551c655f72f5438225c87b4b00acb1671ca7a52f729a61"
    ),
    "results/survey/outcomes-first-run.jsonl": (
        "4bb7ecc3f580629ed82be735bfe59701b412a1afb12cf30b8986cdc2370bbc8b"
    ),
    "results/survey/outcomes-parser5.jsonl": (
        "4443c1ae83eae0d934bc292e45d2a5f1c1e6251d207c4a4c909f682ce2934dff"
    ),
    "results/survey/outcomes-parser6.jsonl": (
        "689cbc2438e5b3f2b2f63f8f5d8dfb847898cfb469092bc4fc9d02a00ee48bf9"
    ),
    "results/survey/outcomes-second-run.jsonl": (
        "f98c650da5f1311da898c8248bea94b056510a0753f82439efc431071dd79c8c"
    ),
    "results/survey/outcomes.jsonl": (
        "95b8db1bf379ac688b6e825a221480c1914a1558f1494b0b28cc9d7527783b13"
    ),
    "results/survey/outline-check-first.jsonl": (
        "8e50609fcd69e8e93b618d111d1c5cccc048a83aac00e1d8e9327af76147d94b"
    ),
    "results/survey/outline-check.jsonl": (
        "0395ca98f7694f56349c283ceb30cbf28875f63393e3c7c08b6bbd98aebaa2bc"
    ),
    "results/survey/population.jsonl": (
        "ed1a8e897f69011cd166fda8405483e7c693c2a1c4102356be1b7a85ab866760"
    ),
    "results/survey/sample.jsonl": (
        "9378ba085e235347c4347ad6ea23c56d645ecc5a38acfad318d0e3703d10c9e4"
    ),
    "results/survey-2/population.jsonl": (
        "acf25b4280604fe934703b088e6974dce24032192c2a834cbbd8e68e2a84855e"
    ),
    "results/survey-2/sample.jsonl": (
        "f87f2b6977e272eca6cf2ec1d0208d1067671056eefede83cd0351079b8811f5"
    ),
    "results/survey-2/outcomes.jsonl": (
        "8d0114ac671d34f5d9f6815aa9696618359b825e46befa7077fdb6e59646901f"
    ),
    "results/fields/trial.jsonl": (
        "85988b273ed52fcf1eb6775e358329b6a0f5c22b4483091e1aa5ee537dde9dd7"
    ),
    "results/fields/reread-trial.jsonl": (
        "43cc4311b7f1aec0628c324ff1cea36304be60d2940af8d03fb5368a20e9d612"
    ),
    "results/fields/candidates.jsonl": (
        "88c9a2d023e38b9d3291466f9776323dccd8015bb0f9f8ee9fa33dd23f2c1908"
    ),
    "results/fields/marks.jsonl": (
        "6e57b828688e61a2dfbfb31c3d65a1c9dfc028b5b0f48649a063b7f030fbfa67"
    ),
    "results/fields/answers.csv": (
        "cafaa523277b51675aefb64e1072a784dfb8b5b11b98b7c7e676907a7dd509b9"
    ),
    "results/fields/answers-key.csv": (
        "d781f9c25f4c4e19b5b8f08dd1f8d2e476396e42ab5ae34c572c0cba7f4d8988"
    ),
    "results/fields/judge.jsonl": (
        "42f44d1565085db6ad29db19451588db982dd6602024075641ff099632730a9c"
    ),
    "results/fields/report.md": (
        "62f05b1342e6a3e1459bf675eb86023804f5bd2cc15971d2fa6c1840b0252ba0"
    ),
    "results/fields/marked.md": (
        "1d7be935851008ed620685cb5c4eacf60483084e74bc12d6e3c101c8c27ad725"
    ),
    "results/fields/rehearsal/answers-key.csv": (
        "dbea979cabfefab1e2863a515a9b4e706ec1ad5659879d33476add2e039477d2"
    ),
    "results/fields/rehearsal/answers.csv": (
        "5af2b5675f0281a380b629a19a3742c4091c338299fafc785a0f5ff29e070720"
    ),
    "results/fields/rehearsal/candidates.jsonl": (
        "8378257e5482da4dc8a6de030b305f83a23ac5b9f2ac3e09e55fa51b735e7365"
    ),
    "results/fields/rehearsal/judge.jsonl": (
        "c0c93e4b95b341cde3128d05151a71a1b2757686333e5f12dad84bbfd3918900"
    ),
    "results/fields/rehearsal/marked.md": (
        "ea5069f3429a1bc0516f07111a417fead316cd4ca1314022143e75569498173b"
    ),
    "results/fields/rehearsal/marks.jsonl": (
        "ccd1c0722e655815d1879e163fbc61fabfc8de401479198ab1d93f6bc0c3354e"
    ),
    "results/fields/rehearsal/report.md": (
        "11e8b0ba617396691a1de7d616fb3991d5531ca7fec0099083fec8599811483a"
    ),
}

# Sections 1 to 9 of the first pre-registration: all that stands above its deviations.
SECTIONS_1_TO_9 = "27b0519f41ee27a97b8e2865d3be0f0c79ee0ba9a9779336d1958cdeaf617640"


def tracked() -> list[str]:
    """The files of the two folders that git holds, or a skip where this is no clone."""
    try:
        listed = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "results", "eval_data"],
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not run from a clone of the repository")
    return listed.stdout.split()


@pytest.mark.parametrize("folder", sorted(RECORDS))
def test_the_records_of_a_folder_are_the_files_that_were_made(folder):
    count, digest = RECORDS[folder]
    files = sorted(
        (path for path in (ROOT / folder).iterdir() if path.suffix == ".jsonl"),
        key=lambda path: path.name,
    )
    assert len(files) == count
    lines = "".join(f"{path.name} {file_digest(path)}\n" for path in files)
    assert hashlib.sha256(lines.encode()).hexdigest() == digest


@pytest.mark.parametrize("name", sorted(FILES))
def test_a_file_is_the_bytes_that_were_made(name):
    # Also on Windows: .gitattributes keeps every text file with the line ends it was
    # committed with, and the sheets that a judge named by their digest byte for byte.
    assert file_digest(ROOT / name) == FILES[name]


def test_the_first_pre_registration_stands_as_it_was_above_its_deviations():
    whole = (ROOT / "eval_data" / "PREREGISTRATION.md").read_bytes()
    before, heading, _ = whole.partition(b"\n## 10. Deviations\n")
    assert heading and hashlib.sha256(before).hexdigest() == SECTIONS_1_TO_9


def test_every_file_under_the_two_folders_is_held_or_is_a_text_that_is_written_on():
    # A file that a later run leaves behind has to be put into one of the lists.
    names = set(tracked())
    in_a_folder = {
        name
        for name in names
        if name.endswith(".jsonl") and Path(name).parent.as_posix() in RECORDS
    }
    assert names == in_a_folder | set(FILES) | WRITTEN_ON
    assert not set(FILES) & WRITTEN_ON and not in_a_folder & set(FILES)


def test_the_folders_of_the_second_evaluation_have_the_digests_that_its_own_tests_hold():
    # Made in the same way in both places, so the two cannot drift apart unnoticed.
    from test_archives_runs import RECORDS as theirs

    assert RECORDS["results/runs/archives"] == theirs["archives"]
    assert RECORDS["results/runs/archives-rehearsal"] == theirs["rehearsal"]
