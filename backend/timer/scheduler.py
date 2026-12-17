# timer/scheduler.py
# import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from .tasks import query_teacher_course_info
from .tasks import update_daily_process
# from apscheduler.triggers.cron import CronTrigger

# logger = logging.getLogger(__name__)

class TimerScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()  # 使用异步调度器
        self.jobs = {
            "teacher_course_query": {
                "func": query_teacher_course_info,
                "trigger": IntervalTrigger(minutes=60)
            },
            "daily_process_update": {
                "func": update_daily_process,  # 假设update_daily_process是异步函数
                "trigger": CronTrigger(hour=6, minute=0)  # 每天6点执行
            }
            # "db_backup": {
            #     "func": backup_database,
            #     "trigger": CronTrigger(hour=2, minute=0)  # 每天凌晨2点
            # },
            # "log_cleanup": {
            #     "func": clean_old_logs,
            #     "trigger": CronTrigger(day_of_week="sun", hour=3)  # 每周日凌晨3点
            # }
        }

    def start(self):
        """启动定时任务"""
        try:
            # 添加定时任务
            for job_id, job_config in self.jobs.items():
                self.scheduler.add_job(
                    func=job_config["func"],
                    trigger=job_config["trigger"],
                    id=job_id,
                    replace_existing=True
                )

            # 启动调度器
            self.scheduler.start()
            print("定时任务调度器已启动")
        except Exception as e:
            print(f"定时任务启动失败: {str(e)}")

    def shutdown(self):
        """关闭定时任务"""
        try:
            if self.scheduler.running:
                self.scheduler.shutdown(wait=False)
                print("定时任务调度器已关闭")
        except Exception as e:
            print(f"定时任务关闭失败: {str(e)}")

    def get_job_status(self):
        """获取所有任务状态"""
        status = {}
        for job_id in self.jobs:
            job = self.scheduler.get_job(job_id)
            status[job_id] = {
                "next_run": job.next_run_time.isoformat() if job else None,
                "last_run": job.last_run_time.isoformat() if job and job.last_run_time else None
            }
        return status