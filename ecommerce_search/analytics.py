from collections import Counter
from .models import SearchEvent, ClickEvent
class Analytics:
    def __init__(self): self.searches=[]; self.clicks=[]
    def record_search(self,query,count,filters=None):
        self.searches.append(SearchEvent(query,count,filters=filters or {}))
    def record_click(self,query,pid,position=0):
        self.clicks.append(ClickEvent(query,pid,position))
    def top_queries(self,n=10):
        return Counter(s.query.lower() for s in self.searches).most_common(n)
    def zero_result_queries(self):
        return sorted({s.query for s in self.searches if s.result_count==0})
    def zero_result_rate(self):
        return (sum(1 for s in self.searches if s.result_count==0)/len(self.searches)) if self.searches else 0.0
    def click_through_rate(self):
        return len(self.clicks)/len(self.searches) if self.searches else 0.0
    def top_clicked(self,n=10):
        return Counter(c.product_id for c in self.clicks).most_common(n)
    def average_results(self):
        return sum(s.result_count for s in self.searches)/len(self.searches) if self.searches else 0.0
    def summary(self):
        return {"searches":len(self.searches),"clicks":len(self.clicks),
                "unique_queries":len({s.query.lower() for s in self.searches}),
                "zero_result_rate":round(self.zero_result_rate(),4),
                "click_through_rate":round(self.click_through_rate(),4),
                "average_results":round(self.average_results(),3),
                "top_queries":self.top_queries(),"top_clicked":self.top_clicked(),
                "zero_result_queries":self.zero_result_queries()}
