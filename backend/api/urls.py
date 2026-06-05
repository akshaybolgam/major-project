from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    CustomTokenObtainPairView,
    DashboardView,
    MetricsJsonView,
    PredictProfileView,
    ReportCsvDownloadView,
    ReportView,
    StatsView,
    TrainModelView,
)


urlpatterns = [
    path("auth/login/", CustomTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("predict-profile/", PredictProfileView.as_view(), name="predict-profile"),
    path("train-model/", TrainModelView.as_view(), name="train-model"),
    path("stats/", StatsView.as_view(), name="stats"),
    path("report/", ReportView.as_view(), name="report"),
    path(
        "report/download/csv/",
        ReportCsvDownloadView.as_view(),
        name="report-csv-download",
    ),
    path("report/metrics/", MetricsJsonView.as_view(), name="report-metrics"),
]

