import logging
import unicodedata
from pathlib import PurePosixPath

from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from analyzers.syntax_analyzer import analyze_syntax
from analyzers.runtime_analyzer import detect_runtime_risks
from analyzers.optimization_analyzer import analyze_optimization
from analyzers.project_dependency_analyzer import (
    analyze_project_dependencies
)
from analyzers.auto_fix_engine import build_auto_fixes


# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("codegreen")


# Source-code and upload security limits
MAX_CODE_SIZE = 2 * 1024 * 1024
MAX_FILE_SIZE = 2 * 1024 * 1024
MAX_PROJECT_FILES = 20
MAX_PROJECT_SIZE = 10 * 1024 * 1024


app = FastAPI(
    title="CodeGreen AI",
    description="AI-powered code analysis, debugging and optimization platform.",
    version="0.10.0"
)


class CodeRequest(BaseModel):
    code: str
    language: str = "python"


def code_size_error_response(code: str):
    """Reject source code larger than the configured UTF-8 byte limit."""

    code_size = len(code.encode("utf-8"))

    if code_size > MAX_CODE_SIZE:
        return JSONResponse(
            status_code=413,
            content={
                "status": "error",
                "message": (
                    f"Source code exceeds the maximum allowed size "
                    f"of {MAX_CODE_SIZE} bytes."
                )
            }
        )

    return None


def validate_filename(filename: str) -> tuple[bool, str, str]:
    """Validate and normalize an uploaded filename."""

    if not filename:
        return False, "", "Filename is required."

    # Normalize path separators first, then canonicalize Unicode.
    normalized = filename.replace("\\", "/")
    normalized = unicodedata.normalize("NFC", normalized)

    if (
        "\x00" in normalized
        or any(ord(char) < 32 for char in normalized)
        or len(normalized) > 1024
    ):
        return False, normalized, "Invalid file path."

    path = PurePosixPath(normalized)
    parts = normalized.split("/")

    if (
        path.is_absolute()
        or any(part in ("", ".", "..") for part in parts)
        or ":" in normalized
        or any(len(part) > 255 for part in parts)
    ):
        return False, normalized, "Invalid file path."

    return True, normalized, ""


async def read_limited_file(
    file: UploadFile,
    limit: int
) -> tuple[bytes | None, str | None]:
    """Read at most limit + 1 bytes to detect oversized uploads."""

    content = await file.read(limit + 1)

    if len(content) > limit:
        return None, "Uploaded file exceeds the allowed size limit."

    return content, None


def internal_error_response(message: str):
    """Return a safe, consistent internal-error response."""

    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": message
        }
    )


@app.get("/")
def home():
    return {
        "project": "CodeGreen AI",
        "version": "0.10.0",
        "message": "CodeGreen AI API is running!"
    }


@app.post("/analyze")
def analyze(request: CodeRequest):
    size_error = code_size_error_response(request.code)
    if size_error is not None:
        return size_error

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

    try:
        return analyze_syntax(request.code)

    except Exception:
        logger.exception("Unexpected error during code analysis.")

        return internal_error_response(
            "An internal error occurred while analyzing the code."
        )


@app.post("/runtime-check")
def runtime_check(request: CodeRequest):
    size_error = code_size_error_response(request.code)
    if size_error is not None:
        return size_error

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

    try:
        return detect_runtime_risks(request.code)

    except Exception:
        logger.exception("Unexpected error during runtime analysis.")

        return internal_error_response(
            "An internal error occurred during runtime-risk analysis."
        )


@app.post("/optimize")
def optimize(request: CodeRequest):
    size_error = code_size_error_response(request.code)
    if size_error is not None:
        return size_error

    language = request.language.lower().strip()

    try:
        return analyze_optimization(
            request.code,
            language
        )

    except Exception:
        logger.exception("Unexpected error during optimization analysis.")

        return internal_error_response(
            "An internal error occurred during optimization analysis."
        )


@app.post("/auto-fix")
def auto_fix(request: CodeRequest):
    size_error = code_size_error_response(request.code)
    if size_error is not None:
        return size_error

    """
    Generate proposed automatic source-code fixes.

    The endpoint does not execute or write the modified code.
    """

    language = request.language.lower().strip()

    if not request.code.strip():
        return {
            "status": "error",
            "language": language,
            "message": "No source code provided.",
            "original_code": request.code,
            "fixed_code": request.code,
            "changes": [],
            "diff": ""
        }

    if language != "python":
        return {
            "status": "not_implemented",
            "language": language,
            "message": (
                "Automatic fixes currently support Python only."
            ),
            "original_code": request.code,
            "fixed_code": request.code,
            "changes": [],
            "diff": ""
        }

    try:
        result = build_auto_fixes(request.code)

        return {
            **result,
            "language": language
        }

    except Exception:
        logger.exception("Unexpected error during automatic code fixing.")

        return internal_error_response(
            "An internal error occurred while generating automatic fixes."
        )


@app.post("/analyze-file")
async def analyze_file(file: UploadFile = File(...)):
    filename = file.filename or ""

    try:
        valid, normalized, error = validate_filename(filename)

        if not valid:
            return {
                "status": "error",
                "filename": filename,
                "message": error,
                "diagnostics": []
            }

        if PurePosixPath(normalized).suffix.lower() != ".py":
            return {
                "status": "not_implemented",
                "filename": filename,
                "message": "Only Python (.py) files are supported currently.",
                "diagnostics": []
            }

        content, error = await read_limited_file(file, MAX_FILE_SIZE)

        if error:
            return {
                "status": "error",
                "filename": filename,
                "message": error,
                "diagnostics": []
            }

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

        try:
            analysis_result = analyze_syntax(code)

        except Exception:
            logger.exception(
                "Unexpected error analyzing uploaded file: %s",
                normalized
            )

            return internal_error_response(
                "An internal error occurred while analyzing the uploaded file."
            )

        return {
            "filename": filename,
            "analysis": analysis_result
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

    try:
        if len(files) > MAX_PROJECT_FILES:
            return {
                "status": "error",
                "message": (
                    f"Project upload exceeds the maximum of "
                    f"{MAX_PROJECT_FILES} files."
                ),
                "files_received": len(files),
                "files_analyzed": 0,
                "successful_files": 0,
                "failed_files": len(files),
                "results": [
                    {
                        "filename": file.filename or "",
                        "status": "error",
                        "message": "Project file-count limit exceeded."
                    }
                    for file in files
                ]
            }

        results = []
        project_files = {}
        valid_project_entries = []
        seen_filenames = set()

        files_analyzed = 0
        successful_files = 0
        failed_files = 0
        total_upload_bytes = 0

        total_lines = 0
        total_characters = 0
        total_runtime_risks = 0
        total_optimization_findings = 0
        total_quality_score = 0
        quality_score_count = 0

        # STEP 1: Read and validate uploaded files.

        for file in files:
            filename = file.filename or ""

            valid, normalized, error = validate_filename(filename)

            if not valid:
                results.append({
                    "filename": filename,
                    "status": "error",
                    "message": error
                })
                failed_files += 1
                continue

            if PurePosixPath(normalized).suffix.lower() != ".py":
                results.append({
                    "filename": normalized,
                    "status": "not_implemented",
                    "message": "Only Python (.py) files are supported."
                })
                failed_files += 1
                continue

            # NFC normalization in validate_filename ensures canonically
            # equivalent Unicode names share the same case-insensitive key.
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

            remaining_project_size = (
                MAX_PROJECT_SIZE - total_upload_bytes
            )

            allowed_size = min(
                MAX_FILE_SIZE,
                remaining_project_size
            )

            content, error = await read_limited_file(
                file,
                allowed_size
            )

            if error:
                if remaining_project_size < MAX_FILE_SIZE:
                    message = (
                        "Project upload exceeds the maximum total "
                        "size of 10 MB."
                    )
                else:
                    message = (
                        "Uploaded file exceeds the maximum file "
                        "size of 2 MB."
                    )

                results.append({
                    "filename": normalized,
                    "status": "error",
                    "message": message
                })
                failed_files += 1
                continue

            total_upload_bytes += len(content)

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

        # STEP 2: Analyze valid project files independently.

        for entry in valid_project_entries:
            normalized = entry["filename"]
            code = entry["code"]

            try:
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

                file_lines = optimization_metrics.get(
                    "total_lines", 0
                )
                file_characters = optimization_metrics.get(
                    "total_characters", 0
                )

                file_runtime_risks = len(
                    runtime_result.get("risks", [])
                )

                file_optimization_findings = len(
                    optimization_result.get("suggestions", [])
                )

                quality_report = optimization_result.get(
                    "quality_report", {}
                )

                quality_score = quality_report.get("score")

                total_lines += file_lines
                total_characters += file_characters
                total_runtime_risks += file_runtime_risks
                total_optimization_findings += (
                    file_optimization_findings
                )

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

            except Exception:
                logger.exception(
                    "Unexpected error analyzing project file: %s",
                    normalized
                )

                results.append({
                    "filename": normalized,
                    "status": "error",
                    "message": (
                        "An internal error occurred while analyzing "
                        "this file."
                    ),
                    "syntax_analysis": {
                        "status": "error",
                        "message": "File analysis could not be completed."
                    },
                    "runtime_analysis": {
                        "status": "skipped",
                        "risks": [],
                        "diagnostics": []
                    },
                    "optimization_analysis": {
                        "status": "skipped",
                        "suggestions": [],
                        "diagnostics": []
                    }
                })

                failed_files += 1
                continue

        # STEP 3: Dependency analysis.

        dependency_analysis_failed = False

        try:
            dependency_result = analyze_project_dependencies(
                project_files
            )

        except Exception:
            logger.exception(
                "Unexpected error during project dependency analysis."
            )

            dependency_analysis_failed = True

            dependency_result = {
                "status": "error",
                "message": (
                    "Project dependency analysis could not be completed."
                ),
                "total_dependencies": 0,
                "internal_dependencies": [],
                "standard_library_imports": [],
                "third_party_imports": [],
                "unresolved_imports": []
            }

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

        if failed_files == 0 and not dependency_analysis_failed:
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
            await file.close()
