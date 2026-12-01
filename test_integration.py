
from fs_tools import (
    read_file,
    list_files,
    write_file,
    search_in_file
)


def test_resume_workflow():

    print("\n========== PHASE 6 INTEGRATION TEST ==========\n")

    # STEP 1: List all resume files
    print("STEP 1: Listing resume files")

    resumes = list_files("resumes")

    assert len(resumes) > 0, "No resume files found"

    print(f"Found {len(resumes)} resumes")

    # STEP 2: Read every resume
    print("\nSTEP 2: Reading resumes")

    for resume in resumes:

        result = read_file(
            f"resumes/{resume['name']}"
        )

        assert result["success"] is True
        assert result["content"] is not None

        print(f"Successfully read: {resume['name']}")

    # STEP 3: Search for Python in every resume
    print("\nSTEP 3: Searching for Python")

    matching_resumes = []

    for resume in resumes:

        result = search_in_file(
            f"resumes/{resume['name']}",
            "Python"
        )

        assert result["success"] is True

        if result["total_matches"] > 0:
            matching_resumes.append({
                "filename": resume["name"],
                "matches": result["total_matches"]
            })

            print(f"Match found: {resume['name']}")

    # STEP 4: Create a report
    print("\nSTEP 4: Creating search report")

    report = "PYTHON RESUME SEARCH REPORT\n"
    report += "=" * 35 + "\n\n"

    for item in matching_resumes:
        report += (
            f"Resume: {item['filename']}\n"
            f"Matches: {item['matches']}\n\n"
        )

    report += (
        f"Total matching resumes: "
        f"{len(matching_resumes)}\n"
    )

    write_result = write_file(
        "summaries/python_resume_report.txt",
        report
    )

    assert write_result["success"] is True

    print(write_result["message"])

    print("\n========== TEST COMPLETED ==========")

    print("\nMatching resumes:", matching_resumes)


if __name__ == "__main__":
    test_resume_workflow()
