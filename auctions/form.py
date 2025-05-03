from django import forms
from  .models import Listing,Bid,Comment

class ListingForm(forms.ModelForm):
    class Meta:
        model=Listing
        fields=['title','description','starting_bid','image_url','category']
        labels={'title':"title of list",'description':"write description of list",'starting_bid':"wirte the starting bid",'category':"Category"}
class BidForm(forms.ModelForm):
    class Meta:
        model = Bid
        fields = ['amount']
        labels = {'amount': "Amount"}
        widgets = {
            'amount': forms.NumberInput(attrs={'placeholder': 'Enter your bid', 'class': 'form-control'})
        }
class CommentForm(forms.ModelForm):
    class Meta:
        model=Comment
        fields=['text']
        widgets={'text':forms.TextInput(attrs={'placeholder':'Add Comment'})}

        