
from pathlib import PurePosixPath

from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel

from analyzers.syntax_analyzer import analyze_syntax
from analyzers.runtime_analyzer import detect_runtime_risks
from analyzers.optimization_analyzer import analyze_optimization
from analyzers.project_dependency_analyzer import (
    analyze_project_dependencies
)


app = FastAPI(
    title="CodeGreen AI",
    description="AI-powered code analysis, debugging and optimization platform.",
    version="0.9.0"
)


class CodeRequest(BaseModel):
    code: str
    language: str = "python"


@app.get("/")
def home():
    return {
        "project": "CodeGreen AI",
        "version": "0.9.0",
        "message": "CodeGreen AI API is running!"
    }


@app.post("/analyze")
def analyze(request: CodeRequest):
    language = request.language.lower().strip()

    if not request.code.strip():
        return {
            "status": "error",
            "language": language,
            "message": "No source code provided.",
            "errors": [],
            "diagnostics": []
        }

    if language != "python":
        return {
            "status": "not_implemented",
            "language": language,
            "message": "Only Python analysis is supported currently.",
            "errors": [],
            "diagnostics": []
        }

    return analyze_syntax(request.code)


@app.post("/runtime-check")
def runtime_check(request: CodeRequest):
    language = request.language.lower().strip()

    if language != "python":
        return {
            "status": "not_implemented",
            "language": language,
            "risks": [],
            "diagnostics": [],
            "message": (
                "Runtime-risk analysis currently supports Python only."
            )
        }

    return detect_runtime_risks(request.code)


@app.post("/optimize")
def optimize(request: CodeRequest):
    return analyze_optimization(
        request.code,
        request.language
    )


@app.post("/analyze-file")
async def analyze_file(file: UploadFile = File(...)):
    filename = file.filename or ""

    if not filename.lower().endswith(".py"):
        return {
            "status": "not_implemented",
            "filename": filename,
            "message": "Only Python (.py) files are supported currently.",
            "diagnostics": []
        }

    try:
        content = await file.read()

        if not content:
            return {
                "status": "error",
                "filename": filename,
                "message": "Uploaded file is empty.",
                "diagnostics": []
            }

        try:
            code = content.decode("utf-8")
        except UnicodeDecodeError:
            return {
                "status": "error",
                "filename": filename,
                "message": "File must use UTF-8 encoding.",
                "diagnostics": []
            }

        result = analyze_syntax(code)

        return {
            "filename": filename,
            "analysis": result
        }

    finally:
        await file.close()


@app.post("/analyze-project")
async def analyze_project(files: list[UploadFile] = File(...)):

    if not files:
        return {
            "status": "error",
            "message": "No project files uploaded.",
            "files_received": 0,
            "files_analyzed": 0,
            "successful_files": 0,
            "failed_files": 0,
            "results": []
        }

    results = []
    project_files = {}
    valid_project_entries = []
    seen_filenames = set()

    files_analyzed = 0
    successful_files = 0
    failed_files = 0

    total_lines = 0
    total_characters = 0
    total_runtime_risks = 0
    total_optimization_findings = 0

    total_quality_score = 0
    quality_score_count = 0

    try:
        # STEP 1: Read and validate every uploaded file.

        for file in files:
            filename = file.filename or ""
            normalized = filename.replace("\\", "/")
            path = PurePosixPath(normalized)

            if (
                not filename
                or path.is_absolute()
                or ".." in path.parts
                or ":" in filename
            ):
                results.append({
                    "filename": filename,
                    "status": "error",
                    "message": "Invalid file path."
                })
                failed_files += 1
                continue

            if path.suffix.lower() != ".py":
                results.append({
                    "filename": normalized,
                    "status": "not_implemented",
                    "message": "Only Python (.py) files are supported."
                })
                failed_files += 1
                continue

            # Reject duplicate normalized filenames.
            filename_key = normalized.casefold()

            if filename_key in seen_filenames:
                results.append({
                    "filename": normalized,
                    "status": "error",
                    "message": (
                        "Duplicate filename in uploaded project. "
                        "Each uploaded file must have a unique path."
                    )
                })
                failed_files += 1
                continue

            seen_filenames.add(filename_key)

            content = await file.read()

            if not content:
                results.append({
                    "filename": normalized,
                    "status": "error",
                    "message": "Uploaded file is empty."
                })
                failed_files += 1
                continue

            try:
                code = content.decode("utf-8")
            except UnicodeDecodeError:
                results.append({
                    "filename": normalized,
                    "status": "error",
                    "message": "File must use UTF-8 encoding."
                })
                failed_files += 1
                continue

            files_analyzed += 1

            project_files[normalized] = code

            valid_project_entries.append({
                "filename": normalized,
                "code": code
            })

        # STEP 2: Analyze valid project files.

        for entry in valid_project_entries:
            normalized = entry["filename"]
            code = entry["code"]

            syntax_result = analyze_syntax(code)

            if syntax_result.get("status") != "success":
                results.append({
                    "filename": normalized,
                    "status": syntax_result.get("status", "error"),
                    "syntax_analysis": syntax_result,
                    "runtime_analysis": {
                        "status": "skipped",
                        "message": (
                            "Runtime analysis skipped because "
                            "syntax analysis failed."
                        ),
                        "risks": [],
                        "diagnostics": []
                    },
                    "optimization_analysis": {
                        "status": "skipped",
                        "message": (
                            "Optimization analysis skipped because "
                            "syntax analysis failed."
                        ),
                        "suggestions": [],
                        "diagnostics": []
                    }
                })

                failed_files += 1
                continue

            runtime_result = detect_runtime_risks(code)

            optimization_result = analyze_optimization(
                code,
                "python",
                project_files=project_files
            )

            optimization_metrics = optimization_result.get(
                "metrics", {}
            )

            total_lines += optimization_metrics.get(
                "total_lines", 0
            )

            total_characters += optimization_metrics.get(
                "total_characters", 0
            )

            total_runtime_risks += len(
                runtime_result.get("risks", [])
            )

            total_optimization_findings += len(
                optimization_result.get("suggestions", [])
            )

            quality_report = optimization_result.get(
                "quality_report", {}
            )

            quality_score = quality_report.get("score")

            if isinstance(quality_score, (int, float)):
                total_quality_score += quality_score
                quality_score_count += 1

            results.append({
                "filename": normalized,
                "status": "success",
                "syntax_analysis": syntax_result,
                "runtime_analysis": runtime_result,
                "optimization_analysis": optimization_result
            })

            successful_files += 1

        # STEP 3: Dependency analysis.

        dependency_result = analyze_project_dependencies(
            project_files
        )

        # STEP 4: Average quality score.

        average_quality_score = (
            round(
                total_quality_score / quality_score_count,
                2
            )
            if quality_score_count > 0
            else None
        )

        # STEP 5: Dependency metrics.

        dependency_metrics = {
            "total_dependency_links": dependency_result.get(
                "total_dependencies", 0
            ),
            "internal_dependency_count": len(
                dependency_result.get("internal_dependencies", [])
            ),
            "standard_library_import_count": len(
                dependency_result.get("standard_library_imports", [])
            ),
            "third_party_import_count": len(
                dependency_result.get("third_party_imports", [])
            ),
            "unresolved_import_count": len(
                dependency_result.get("unresolved_imports", [])
            )
        }

        # STEP 6: Overall project status.

        if failed_files == 0:
            overall_status = "success"
        elif successful_files > 0:
            overall_status = "partial_success"
        else:
            overall_status = "error"

        return {
            "status": overall_status,
            "files_received": len(files),
            "files_analyzed": files_analyzed,
            "successful_files": successful_files,
            "failed_files": failed_files,

            "project_metrics": {
                "total_lines": total_lines,
                "total_characters": total_characters,
                "total_runtime_risks": total_runtime_risks,
                "total_optimization_findings": (
                    total_optimization_findings
                ),
                "average_quality_score": average_quality_score,
                "dependencies": dependency_metrics
            },

            "dependency_analysis": dependency_result,

            "results": results
        }

    finally:
        for file in files:
            if not file.file.closed:
                await file.close()
