from django.shortcuts import render ,redirect
from . import util
import markdown2

def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })
def entry(request,title):
    content=util.get_entry(title)
    if content is None:
        return render(request,"encyclopedia/error.html",{"massage":"there is no page with this title"})

    else:
        html_content=markdown2.markdown(content)
        return render(request,"encyclopedia/entry.html",{"title":title ,"content":html_content})
def search(request):
    query=request.GET.get('q','')
    entries=util.list_entries()
    if query in entries:
        return entry(request,query)
    else:
        results=[item for item in entries if query.lower() in item.lower()]
    return render(request,"encyclopedia/index.html",{"entries":results})


def create(request):
    if request.method=="POST":
        title= request.POST.get("title").strip()
        content= request.POST.get("content").strip()
        
        if util.get_entry(title):
            return render(request,"encyclopedia/create.html",{

                "error":"the page with this title already exists"
            })
        util.save_entry(title,content)

        return redirect(f"/wiki/{title}")
    return render(request,"encyclopedia/create.html")
def edit(request,title):
    if request.method=="POST":
        data=request.POST.get("edit")
        util.save_entry(title,data)
        return redirect('entry',title=title)
    text_md=util.get_entry(title)
    return render(request,'encyclopedia/edit.html',{
        "title":title,
        "markdown_text":text_md
    })
def random(request):
    import random
    random_page=random.choice(util.list_entries())
    return redirect('entry',title=random_page)

