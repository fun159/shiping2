from fastapi import APIRouter
from db.db_mysql import get_statistics_data_from_db
from services.handle_home import get_all_data
from timer.tasks import query_teacher_course_info,update_daily_process

router = APIRouter(
    prefix="/test",
    tags=["test"],
)

@router.get("/test_ktspfx_course_analysis_data")
async def ktspfx_course_analysis_data():
    data = get_all_data()
    total = len(data)
    return {"code":"200",
        "message": "success",
        "data":data,
        "total":total
    }

@router.get("/test_ktspfx_statistics_data")
async def ktspfx_course_analysis_data():
    data = get_statistics_data_from_db()
    total = len(data)
    return {"code":"200",
        "message": "success",
        "data":data,
        "total":total
    }

@router.get("/test_ktspfx_course_analysis_data_limit100")
async def ktspfx_course_analysis_data_limit100():
    data = get_all_data()
    total = len(data)
    data = data[:100]
    return {"code":"200",
        "message": "success",
        "data":data,
        "total":total
    }

@router.get("/test_ktspfx_statistics_datalimit100")
async def ktspfx_course_analysis_data_limit100():
    data = get_statistics_data_from_db()[:101]
    total = len(data)
    data = data[:100]
    return {"code":"200",
        "message": "success",
        "data":data,
        "total":total
    }

# 统计数据，调用接口后重新统计数据
@router.get("/statistics")
async def test_statistics():
    await query_teacher_course_info()
    return {"code":"200",
        "message": "success"
    }

# 统计数据，调用接口后重新统计数据
@router.get("/process")
async def update_statistics():
    await update_daily_process()
    return {"code":"200",
        "message": "success"
    }

@router.get("/get_process")
async def get_statistics():
    await update_daily_process()
    return {"code":"200",
        "message": "success"
    }