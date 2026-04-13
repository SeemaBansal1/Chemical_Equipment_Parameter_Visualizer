from django.db import models


class UploadHistory(models.Model):
    """Stores metadata and analytics for the last CSV uploads."""
    
    filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    record_count = models.IntegerField(default=0)
    
    # Analytics fields
    avg_flowrate = models.FloatField(default=0.0)
    avg_pressure = models.FloatField(default=0.0)
    avg_temperature = models.FloatField(default=0.0)
    
    # Store type distribution as JSON: {"Centrifugal": 5, "Gate": 3, ...}
    type_distribution = models.JSONField(default=dict)
    
    # Store raw data for table display and PDF generation
    raw_data = models.JSONField(default=list)
    
    class Meta:
        ordering = ['-uploaded_at']
        verbose_name_plural = 'Upload Histories'
    
    def __str__(self):
        return f"{self.filename} - {self.uploaded_at.strftime('%Y-%m-%d %H:%M')}"
    
    @classmethod
    def cleanup_old_records(cls, keep_count=5):
        """Keep only the most recent `keep_count` records."""
        ids_to_keep = cls.objects.order_by('-uploaded_at')[:keep_count].values_list('id', flat=True)
        cls.objects.exclude(id__in=list(ids_to_keep)).delete()
