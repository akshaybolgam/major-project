import csv
import io

from django.db.models import Count
from django.http import HttpResponse
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from ml_model.predict import (
    ModelNotTrainedError,
    get_feature_importances,
    get_training_metrics,
    predict_profile,
)
from ml_model.train import train_and_select_model

from .models import Prediction
from .models import Prediction
from .serializers import PredictionInputSerializer, PredictionSerializer, CustomTokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        print("DEBUG: CustomTokenObtainPairView.post called")
        return super().post(request, *args, **kwargs)


class PredictProfileView(APIView):
    """
    POST /predict-profile/
    Predict whether a social media profile is Fake or Real.
    """

    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request, *args, **kwargs):
        serializer = PredictionInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            result = predict_profile(
                username=data["username"],
                bio=data.get("bio", ""),
                tweets=data.get("tweets", ""),
                followers=data["followers"],
                following=data["following"],
                profile_image_flag=data["profile_image_flag"],
                account_age_days=data.get("account_age_days", 0),
                tweet_count=data.get("tweet_count", 0),
            )
        except ModelNotTrainedError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        prediction = Prediction.objects.create(
            user=request.user if request.user.is_authenticated else None,
            username=data["username"],
            bio=data.get("bio", ""),
            tweets=data.get("tweets", ""),
            followers=data["followers"],
            following=data["following"],
            tweet_count=data.get("tweet_count", 0),
            profile_image_flag=data["profile_image_flag"],
            account_age_days=data.get("account_age_days", 0),
            platform=data.get("platform", "twitter"),
            prediction_label=result["prediction"],
            probability=result["probability"],
        )

        return Response(
            {
                "prediction": result["prediction"],
                "probability": result["probability"],
                "prediction_id": prediction.id,
            }
        )


class TrainModelView(APIView):
    """
    POST /train-model/
    Trigger model training on the latest datasets.
    Restricted to admin users.
    """

    permission_classes = (permissions.IsAdminUser,)

    def post(self, request, *args, **kwargs):
        summary = train_and_select_model()
        return Response(summary)


class StatsView(APIView):
    """
    GET /stats/
    Return overall model metrics and high-level prediction stats.
    """

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        metrics = get_training_metrics()

        total_predictions = Prediction.objects.count()
        label_counts = (
            Prediction.objects.values("prediction_label")
            .annotate(count=Count("id"))
            .order_by()
        )

        fake_count = next(
            (item["count"] for item in label_counts if item["prediction_label"] == "Fake"),
            0,
        )
        real_count = next(
            (item["count"] for item in label_counts if item["prediction_label"] == "Real"),
            0,
        )

        return Response(
            {
                "model_accuracy": metrics.get("best_model_metrics", {}).get("accuracy"),
                "model_f1": metrics.get("best_model_metrics", {}).get("f1"),
                "model_precision": metrics.get("best_model_metrics", {}).get("precision"),
                "model_recall": metrics.get("best_model_metrics", {}).get("recall"),
                "confusion_matrix": metrics.get("best_model_metrics", {}).get(
                    "confusion_matrix"
                ),
                "best_model": metrics.get("best_model"),
                "total_predictions": total_predictions,
                "fake_count": fake_count,
                "real_count": real_count,
            }
        )


class ReportView(APIView):
    """
    GET /report/
    Return prediction history (paginated list).
    """

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        if request.user.is_staff:
            queryset = Prediction.objects.all()
        else:
            queryset = Prediction.objects.filter(user=request.user)
        
        serializer = PredictionSerializer(queryset, many=True)
        return Response(serializer.data)


class ReportCsvDownloadView(APIView):
    """
    GET /report/download/csv/
    Download all predictions as a CSV file.
    """

    permission_classes = (permissions.IsAdminUser,)

    def get(self, request, *args, **kwargs):
        predictions = Prediction.objects.all()

        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(
            [
                "id",
                "user_id",
                "username",
                "bio",
                "tweets",
                "followers",
                "following",
                "tweet_count",
                "profile_image_flag",
                "account_age_days",
                "prediction_label",
                "probability",
                "created_at",
            ]
        )

        for p in predictions:
            writer.writerow(
                [
                    p.id,
                    p.user_id,
                    p.username,
                    p.bio,
                    p.tweets,
                    p.followers,
                    p.following,
                    p.tweet_count,
                    p.profile_image_flag,
                    p.account_age_days,
                    p.prediction_label,
                    p.probability,
                    p.created_at.isoformat(),
                ]
            )

        buffer.seek(0)
        response = HttpResponse(buffer, content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="predictions_report.csv"'
        return response


class MetricsJsonView(APIView):
    """
    GET /report/metrics/
    Return raw model metrics JSON for analytics.
    """

    permission_classes = (permissions.IsAdminUser,)

    def get(self, request, *args, **kwargs):
        metrics = get_training_metrics()
        feature_importances = get_feature_importances()
        return Response(
            {
                "metrics": metrics,
                "feature_importances": feature_importances,
            }
        )


from .utils_graphs import (
    generate_confusion_matrix,
    generate_feature_importance,
    generate_class_distribution,
    generate_correlation_heatmap,
    generate_correlation_heatmap,
    generate_model_comparison,
    generate_feature_averages
)

class DashboardView(APIView):
    """
    GET /dashboard/
    Return aggregated metrics and base64 encoded graphs for the Admin Dashboard.
    """
    permission_classes = (permissions.IsAuthenticated, permissions.IsAdminUser)

    def get(self, request, *args, **kwargs):
        try:
            # 1. Load Metrics
            metrics = get_training_metrics()
            feature_importances = get_feature_importances()
            
            # 2. Calculate Stats
            total_predictions = Prediction.objects.count()
            fake_counts = Prediction.objects.filter(prediction_label="Fake").count()
            real_counts = Prediction.objects.filter(prediction_label="Real").count()
            
            # 3. Generate Graphs
            graphs = {}
            
            # Confusion Matrix
            if metrics and "best_model_metrics" in metrics:
                cm = metrics["best_model_metrics"].get("confusion_matrix")
                if cm:
                    try:
                        graphs["confusion_matrix"] = generate_confusion_matrix(cm)
                    except Exception as e:
                        print(f"Error generating confusion matrix: {e}")
            
            # Feature Importance
            if feature_importances:
                try:
                    graphs["feature_importance"] = generate_feature_importance(feature_importances)
                except Exception as e:
                    print(f"Error generating feature importance: {e}")
                
            # Class Distribution (Training)
            if metrics and "eda" in metrics and "class_distribution" in metrics["eda"]:
                try:
                    graphs["class_distribution"] = generate_class_distribution(metrics["eda"]["class_distribution"])
                except Exception as e:
                    print(f"Error generating class distribution: {e}")
                
            # Correlation Heatmap
            if metrics and "eda" in metrics and "correlation_matrix" in metrics["eda"]:
                try:
                    graphs["correlation_heatmap"] = generate_correlation_heatmap(metrics["eda"]["correlation_matrix"])
                except Exception as e:
                    print(f"Error generating correlation heatmap: {e}")
                
            # Model Comparison
            if metrics and "all_models" in metrics:
                try:
                    graphs["model_comparison"] = generate_model_comparison(metrics["all_models"])
                except Exception as e:
                    print(f"Error generating model comparison: {e}")

            # Feature Averages
            if metrics and "eda" in metrics and "feature_averages" in metrics["eda"]:
                try:
                    graphs["feature_averages"] = generate_feature_averages(metrics["eda"]["feature_averages"])
                except Exception as e:
                    print(f"Error generating feature averages: {e}")

            # 4. Prepare Response
            best_metrics = metrics.get("best_model_metrics", {}) if metrics else {}
            
            # Get macro avg metrics from classification report if available
            clf_report = best_metrics.get("classification_report", {})
            macro_avg = clf_report.get("macro avg", {})
            
            accuracy = best_metrics.get("accuracy", 0)
            precision = macro_avg.get("precision", best_metrics.get("precision", 0))
            recall = macro_avg.get("recall", best_metrics.get("recall", 0))
            f1_score = macro_avg.get("f1-score", best_metrics.get("f1", 0))

            data = {
                "accuracy": accuracy,
                "precision": precision,
                "recall": recall,
                "f1_score": f1_score,
                "total_predictions": total_predictions,
                "fake_detected": fake_counts,
                "real_detected": real_counts,
                "graphs": graphs
            }
            
            return Response(data)
        except Exception as e:
            import traceback
            traceback.print_exc()
            return Response({"error": str(e), "trace": traceback.format_exc()}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
