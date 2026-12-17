from urllib import request
from fastapi import APIRouter, HTTPException, Depends
import pandas as pd


from services.handle_home import get_all_data

router = APIRouter(
    prefix="/first_three_rows",
    tags=["first_three_rows"],
)

@router.get("/first_three_rows_info")
async def first_three_rows_info():
    data = get_all_data()
    data = pd.DataFrame(data)
    data= data[["semester","course_name","teacher","classroom","date",
      "class_time","enrollment","attendance","three_front_rate","class_name"]]
    data.rename(columns={'three_front_rate': 'rate'}, inplace=True)
    data = data.to_dict("records")
    total = data.__len__()
    return {"code":"200",
        "message": "success",
        "data":data,
        "total":total
    }


