from django.db import models
from accounts.models import User

class Video(models.Model):
    CATEGORY_CHOICES = [
        ('live', 'Live Streams'),
        ('popular', 'Popular'),
        ('recent', 'Recent'),
        ('most_watched', 'Most Watched'),
    ]
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='videos')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    youtube_url = models.URLField()
    thumbnail = models.ImageField(upload_to='thumbnails/', blank=True, null=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='recent')
    is_live = models.BooleanField(default=False)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def youtube_id(self):
        url = self.youtube_url
        if 'v=' in url:
            return url.split('v=')[1].split('&')[0]
        if 'youtu.be/' in url:
            return url.split('youtu.be/')[1].split('?')[0]
        if 'embed/' in url:
            return url.split('embed/')[1].split('?')[0]
        return ''

    def like_count(self):
        return self.likes.count()

    def comment_count(self):
        return self.comments.count()

    def share_count(self):
        return self.shares.count()

    def __str__(self):
        return self.title


class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'video']


class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name='comments')
    comment = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user}: {self.comment[:50]}"


class Share(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name='shares')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'video']
