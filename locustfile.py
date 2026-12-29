from locust import HttpUser, task, between

class MentorMeetStudent(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        """每个模拟用户启动时先登录学生账号"""
        self.client.post("/login", data={
            "email": "aina@student.edu",   
            "password": "password123"
        })

    @task(2)
    def view_available_slots(self):
        """访问可预约时间段页面（权重更高）"""
        self.client.get("/student/slots")

    @task(1)
    def view_my_requests(self):
        """访问我的预约列表页面"""
        self.client.get("/student/requests")