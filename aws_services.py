import os
import boto3

def publish_booking_notification(booking):
    """Publishes to SNS when SNS_TOPIC_ARN is configured; otherwise safely skips."""
    topic_arn = os.getenv("SNS_TOPIC_ARN")
    if not topic_arn:
        return "SNS not configured; notification skipped."
    try:
        sns = boto3.client("sns", region_name=os.getenv("AWS_REGION", "ap-south-1"))
        message = (
            f"Movie Magic booking: {booking['booking_id']}\n"
            f"Movie: {booking['movie']}\nCity: {booking['city']}\n"
            f"Theatre: {booking['theatre']}\nDate: {booking['date']} {booking['time']}\n"
            f"Seats: {booking['seats']}\nTotal: INR {booking['total']}"
        )
        sns.publish(TopicArn=topic_arn, Subject="Movie Magic booking notification", Message=message)
        return "SNS notification published."
    except Exception as exc:
        # Do not fail the booking just because notification delivery failed.
        return f"SNS publish failed: {type(exc).__name__}"
