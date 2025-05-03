from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render,redirect
from django.urls import reverse
from .models import User,Listing,Bid,Comment,Watchlist,Category
from .form import ListingForm,BidForm,CommentForm
from django.contrib.auth.decorators import login_required

def index(request):
    listings=Listing.objects.filter(is_active=True)
    return render(request, "auctions/index.html",{'listings':listings})


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")
@login_required   
def create(request):
    if request.method=="POST":
        form=ListingForm(request.POST)
        if form.is_valid():
            listing=form.save(commit=False)
            listing.creator=request.user
            listing.save()
            return redirect('index')
    else:
        form=ListingForm()
        return render(request,'auctions/create_list.html',{'form':form})
@login_required   
def listing_page(request, listing_id):
    listing = Listing.objects.get(id=listing_id)
    bid = listing.bids.all()
    comments = listing.comments.all()
    watch_entry=Watchlist.objects.filter(user=request.user,listing=listing).first()
 # handle watchlist
    if 'watchlist' in request.POST:
        if watch_entry:
            watch_entry.delete()
        else:
            Watchlist.objects.create(user=request.user,listing=listing)
             # handle close button
    show=False
    if request.user==listing.creator:
        show=True

    if request.method == "POST":

        # close button 
        if 'close' in request.POST:
            listing.is_active=False
            listing.save()
            return render(request,'auctions/close.html',{
                'user':request.user,
                'price':bid.last().amount,
                'time':bid.last().created_at })
        

        form = BidForm(request.POST)
        formc = CommentForm(request.POST)

        if form.is_valid():
            bid_amount = form.cleaned_data['amount']

            # Check if there are existing bids
            if bid.exists():
                if bid.last().amount >= bid_amount:
                    return render(request, 'auctions/listingpage.html', {
                        'listing': listing,
                        'comments': comments,
                        'bid': bid,
                        'bid_form': form,
                        'comment_form': formc,
                        'message': "The bid must be greater than the current bid.",
                        'show':show
                    })
            else:
                if listing.starting_bid >= bid_amount:
                    return render(request, 'auctions/listingpage.html', {
                        'listing': listing,
                        'comments': comments,
                        'bid': bid,
                        'bid_form': form,
                        'comment_form': formc,
                        'message': "The bid must be greater than the starting bid.",
                        'show':show
                    })

            # Save the new bid
            bid_form = form.save(commit=False)
            bid_form.user = request.user
            bid_form.listing = listing
            bid_form.save()

        if formc.is_valid():
            comment_form = formc.save(commit=False)
            comment_form.user = request.user
            comment_form.listing = listing
            comment_form.save()

        return render(request, 'auctions/listingpage.html', {
            'listing': listing,
            'comments': comments,
            'bid': bid,
            'bid_form': BidForm(),  # Empty form after submission
            'comment_form': CommentForm(),  # Empty comment form after submission
            'show':show
        })

    else:
        # GET request   
        form = BidForm()
        formc = CommentForm()

    return render(request, 'auctions/listingpage.html', {
        'listing': listing,
        'comments': comments,
        'bid': bid,
        'bid_form': form,
        'comment_form': formc,
        'show':show
    })
@login_required
def watch_list(request):
    watchlists=Watchlist.objects.filter(user=request.user)
    listings = [watchlist.listing for watchlist in watchlists]
    return render(request,'auctions/watchlist.html',{'listings':listings})

def category(request):
    categories=Category.objects.all()
    return render(request,'auctions/category.html',{'categories':categories})
@login_required
def category_name (request,name):
    categorys=Category.objects.get(name=name)
    listings=categorys.listings.all()
    return render(request,'auctions/indexcategory.html',{'listings':listings})
    
            

