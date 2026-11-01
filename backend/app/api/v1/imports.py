import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import Import, ImportRow, User
from app.schemas.schemas import (
    ColumnMappingCommit,
    ImportCommitResponse,
    ImportPreviewResponse,
    ImportUploadResponse,
)
from app.services.import_service import import_service

router = APIRouter(prefix="/imports", tags=["Imports"])


@router.post("/upload", response_model=ImportUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    plant_id: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        content = await file.read()
        headers, rows, file_type = import_service.parse_file(content, file.filename)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {str(e)}")

    import_id = str(uuid.uuid4())
    suggested = import_service.detect_mapping(headers)

    import_record = Import(
        id=import_id,
        organization_id=current_user.organization_id,
        plant_id=plant_id,
        filename=file.filename,
        file_type=file_type,
        status="UPLOADED",
        total_rows=len(rows),
        created_by=current_user.name,
    )
    db.add(import_record)

    # Store raw rows for preview
    for idx, r in enumerate(rows[:500]):  # store first 500 rows for preview speed
        row_rec = ImportRow(
            id=str(uuid.uuid4()),
            import_id=import_id,
            row_number=idx + 1,
            raw_data=r,
            status="PENDING",
        )
        db.add(row_rec)

    await db.commit()

    return ImportUploadResponse(
        import_id=import_id,
        filename=file.filename,
        file_type=file_type,
        headers=headers,
        suggested_mapping=suggested,
        sample_rows=rows[:5],
        total_rows=len(rows),
    )


@router.post("/{import_id}/preview", response_model=ImportPreviewResponse)
async def preview_mapping(
    import_id: str,
    mapping_data: ColumnMappingCommit,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Fetch import record
    stmt = select(Import).where(Import.id == import_id, Import.organization_id == current_user.organization_id)
    res = await db.execute(stmt)
    import_job = res.scalars().first()
    if not import_job:
        raise HTTPException(status_code=404, detail="Import job not found")

    # Fetch stored rows
    row_stmt = select(ImportRow).where(ImportRow.import_id == import_id).order_by(ImportRow.row_number)
    row_res = await db.execute(row_stmt)
    db_rows = row_res.scalars().all()

    raw_data_list = [r.raw_data for r in db_rows]
    valid_rows, invalid_rows, dupes = await import_service.validate_rows(
        db=db,
        organization_id=current_user.organization_id,
        rows=raw_data_list,
        mapping=mapping_data.mapping,
    )

    import_job.column_mapping = mapping_data.mapping
    import_job.valid_rows = len(valid_rows)
    import_job.invalid_rows = len(invalid_rows)
    import_job.duplicate_rows = dupes
    await db.commit()

    return ImportPreviewResponse(
        import_id=import_id,
        total_rows=len(raw_data_list),
        valid_rows=len(valid_rows),
        invalid_rows=len(invalid_rows),
        duplicate_rows=dupes,
        sample_valid=[v["parsed"] for v in valid_rows[:5]],
        sample_errors=[{"row": inv["row_number"], "errors": inv["errors"], "raw": inv["raw"]} for inv in invalid_rows[:5]],
    )


@router.post("/{import_id}/commit", response_model=ImportCommitResponse)
async def commit_import(
    import_id: str,
    mapping_data: ColumnMappingCommit,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Import).where(Import.id == import_id, Import.organization_id == current_user.organization_id)
    res = await db.execute(stmt)
    import_job = res.scalars().first()
    if not import_job:
        raise HTTPException(status_code=404, detail="Import job not found")

    row_stmt = select(ImportRow).where(ImportRow.import_id == import_id).order_by(ImportRow.row_number)
    row_res = await db.execute(row_stmt)
    db_rows = row_res.scalars().all()

    raw_data_list = [r.raw_data for r in db_rows]
    valid_rows, _, _ = await import_service.validate_rows(
        db=db,
        organization_id=current_user.organization_id,
        rows=raw_data_list,
        mapping=mapping_data.mapping,
    )

    if not valid_rows:
        raise HTTPException(status_code=400, detail="No valid records to import")

    plant_id = mapping_data.plant_id or import_job.plant_id
    imported_count = await import_service.commit_import(
        db=db,
        organization_id=current_user.organization_id,
        import_id=import_id,
        valid_items=valid_rows,
        default_plant_id=plant_id,
        user_id=current_user.id,
    )

    return ImportCommitResponse(
        import_id=import_id,
        imported_count=imported_count,
        status="SUCCESS",
        message=f"Successfully imported {imported_count} equipment items into NEOBRAM inventory.",
    )
