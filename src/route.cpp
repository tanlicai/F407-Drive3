// Grid in tenths of a millimetre. Top and bottom routing, GND and VM inner planes.
#include <bits/stdc++.h>
using namespace std;
const int W=1661,H=1161,N=W*H,inf=1e9;
int obs[2*N],hole[N],distv[2*N],prevp[2*N],tree[2*N],wide[2*N];
int dx[]={1,1,0,-1,-1,-1,0,1},dy[]={0,1,1,1,0,-1,-1,-1};
int X(int p){return p%W;} int Y(int p){return (p%N)/W;}
int point(double x,double y){return round(x*10)+W*int(round(y*10));}
int oct(int a,int b){
 int x=abs(X(a)-X(b)),y=abs(Y(a)-Y(b));
 return 10*max(x,y)+4*min(x,y);
}
void mark(int &o,int n){o=(o==0||o==n)?n:-1;}
struct Route {
 vector<int> area,center;
 string lines;
 bool missing=false;
};
Route routes[256];
int cover[3*N],historyCost[3*N],penalty=12;
int stamps[3*N],stamp;
bool dynamicRoute=false;
void paint(int p,int n){
 if(stamps[p]!=stamp){stamps[p]=stamp;routes[n].area.push_back(p);}
}
int price(int p){return dynamicRoute ? historyCost[p]+penalty*cover[p] : 0;}
void block(int n,int l,double x,double y,double u,double v,double r,bool pad=false,bool via=false){
 double R=r+.46;
 for(int i=max(0,int((min(x,u)-R)*10));i<=min(W-1,int((max(x,u)+R)*10+1));i++)
 for(int j=max(0,int((min(y,v)-R)*10));j<=min(H-1,int((max(y,v)+R)*10+1));j++){
  double a=i*.1-x,b=j*.1-y;
  if(pad){a=max(0.,abs(a)-abs(x-u));b=max(0.,abs(b)-abs(y-v));}
  else if(x!=u||y!=v){
   double f=clamp((a*(u-x)+b*(v-y))/((u-x)*(u-x)+(v-y)*(v-y)),0.,1.);
   a-=f*(u-x);b-=f*(v-y);
  }
  int p=i+W*j;
  double d=hypot(a,b)-r;
  if(dynamicRoute){
   if(d<.435)paint(2*N+p,n);
   for(int z=0;z<2;z++)if((l==0||l==z+1)&&d<.2249)paint(p+z*N,n);
   if(via&&d<.38)hole[p]=-1;
   continue;
  }
  if(d<.435)mark(hole[p],(pad||via)?-1:n);
  for(int z=0;z<=1;z++)if(l==0||l==z+1){
   if(d<.2249)mark(obs[p+N*z],n);
   if(d<.28)mark(wide[p+N*z],n);
  }
 }
}
void padBlock(int n,int l,double x,double y,double w,double h){
 // Symmetric extension of the rectangle before the scan.
 for(int i=int((x-w/2-.5)*10);i<=(x+w/2+.5)*10;i++)
 for(int j=int((y-h/2-.5)*10);j<=(y+h/2+.5)*10;j++){
  int p=i+W*j;
  double d=hypot(max(0.,abs(i*.1-x)-w/2),max(0.,abs(j*.1-y)-h/2));
  if(d<.435)hole[p]=-1;
  for(int z=0;z<=1;z++)if(l==0||l==z+1){
   if(d<.2249)mark(obs[p+N*z],n);
   if(d<.28)mark(wide[p+N*z],n);
  }
 }
}
bool freeAt(int v,int n){return v==0||v==n;}
map<int,vector<int>> pads,seed;
set<int> th;
vector<int> order;
void connect(int n){
 ++stamp;
 auto &route=routes[n];
 ostringstream log;
 bool plane=n<3;
 auto todo=pads[n],done=seed[n];
 auto add=[&](int p){
  if(tree[p]!=n){tree[p]=n;done.push_back(p);}
  if(th.count(p%N)){tree[p%N+N]=n;tree[p%N]=n;}
 };
 if(done.empty()&&!plane){add(todo.front());todo.erase(todo.begin());}
 else for(int p:seed[n])tree[p]=n;
 vector<int> touched;
 while(todo.size()){
  int start=0,goal=0,mind=inf;
  if(!plane)for(int j=0;j<(int)todo.size();j++)for(int p:done){
   int d=oct(todo[j],p);
   if(d<mind){start=j;mind=d;goal=p;}
  }
  int a=todo[start];todo.erase(todo.begin()+start);
  if(tree[a]==n||(plane&&th.count(a)))continue;
  priority_queue<array<int,3>> q;
  auto push=[&](int p,int dist,int prev){
   if(distv[p]<=dist)return;
   if(distv[p]==inf)touched.push_back(p);
   distv[p]=dist;prevp[p]=prev;
   q.push({-dist-(plane?0:oct(p,goal)*11/10),-dist,p});
  };
  push(a,0,-1);if(th.count(a))push(a+N,0,-1);
  int end=-1;
  while(!q.empty()){
   auto [val,c,p]=q.top();q.pop();c=-c;
   if(c!=distv[p])continue;
   if(tree[p]==n){end=p;break;}
   if(freeAt(hole[p%N],n)){
    if(plane){end=p;break;}
    push(p<N?p+N:p-N,c+175+price(2*N+p%N)*3,p);
   }
   if(c>(plane?1800:mind*2.4+7500))continue;
   for(int i=0;i<8;i++){
    int d=dx[i]+dy[i]*W,b=p+d;
    if(X(b)<9||X(b)>W-10||Y(b)<9||Y(b)>H-10||!freeAt(obs[b],n))continue;
    int cost=(i%2?14:10)+(prevp[p]>=0&&p-prevp[p]!=d?8:0);
    if(!freeAt(wide[b],n))cost+=n==3||n==4?7:1;
    push(b,c+cost+price(b),p);
   }
  }
  for(int p:touched)distv[p]=inf;
  touched.clear();
  if(end<0){route.missing=true;if(penalty>=12)cerr<<"open "<<n<<" "<<X(a)<<" "<<Y(a)<<" -> "<<X(goal)<<" "<<Y(goal)<<endl;continue;}
  auto via=[&](int p){
   route.center.push_back(2*N+p%N);double x=X(p)*.1,y=Y(p)*.1;
   log<<n<<" 0 0.55 "<<x<<" "<<y<<" 0 0\n";
   block(n,0,x,y,x,y,.275,false,true);add(p%N+N);add(p%N);
  };
  if(plane&&tree[end]!=n)via(end);
  route.center.push_back(end);int p=end;
  while(prevp[p]>=0){
   int d=prevp[p]-p,b=p;
   bool fat=freeAt(wide[p],n);
   while(prevp[p]>=0&&prevp[p]-p==d){
    route.center.push_back(p);add(p);p=prevp[p];fat&=freeAt(wide[p],n);
   }
   if(abs(d)==N)via(p);
   else{
    double w=!dynamicRoute&&fat&&(n<=4)?.235:.13,x=X(b)*.1,y=Y(b)*.1,u=X(p)*.1,v=Y(p)*.1;
    log<<n<<" "<<b/N+1<<" "<<w<<" "<<x<<" "<<y<<" "<<u<<" "<<v<<"\n";
    block(n,b/N+1,x,y,u,v,w/2);
   }
  }
  add(p);
 }
 route.lines=log.str();
 for(int i:done){tree[i]=0;if(th.count(i%N))tree[i%N]=tree[i%N+N]=0;}
}
int main(){
 fill_n(distv,2*N,inf);
 int n,l;double x,y,w,h,u,v;string k;
 while(cin>>k>>n){
  if(k=="order"){order.push_back(n);continue;}
  cin>>l>>w>>x>>y>>u>>v;
  if(k=="pad"){
   padBlock(n,l,x,y,w,u);
   if(n>0&&v)pads[n].push_back(point(x,y));
   if(l==0)th.insert(point(x,y));
  }else{
   bool via=!l;
   block(n,l,x,y,u,v,w/2,false,via);
   int steps=max(1,int(ceil(hypot(u-x,v-y)*10)));
   if(k!="guard"&&(via||n>2))for(int j=0;j<=steps;j++){
    int p=point(x+(u-x)*j/steps,y+(v-y)*j/steps);
    if(l!=2)seed[n].push_back(p);
    if(l!=1)seed[n].push_back(p+N);
   }
  }
 }
 for(int n:order)if(n<=2)connect(n);
 static int keep[N];copy_n(hole,N,keep);
 dynamicRoute=true;
 set<int> retry(order.begin(),order.end());retry.erase(1);retry.erase(2);
 int best=100000;
 for(int pass=0;pass<70;pass++){
  for(int n:order)if(retry.count(n)){
   for(int p:routes[n].area)cover[p]--;
   routes[n]=Route();
   connect(n);
   for(int p:routes[n].area){cover[p]++;if(p>=2*N)hole[p%N]=keep[p%N];}
  }
  retry.clear();int conflicts=0;
  for(int n:order)if(n>2){
   auto &r=routes[n];
   if(r.missing){conflicts+=500;retry.insert(n);}
   for(int p:r.center)if(cover[p]>1){
    retry.insert(n);conflicts++;
    historyCost[p]+=16;
   }
  }
  cerr<<pass<<" conflicts "<<conflicts<<" retry "<<retry.size()<<" ";
  for(int i:retry)cerr<<i<<",";
  cerr<<endl;
  if(conflicts<best){
   best=conflicts;
   ofstream f(".work/current");
   for(int i:order)f<<routes[i].lines;
  }
  if(!conflicts)break;
  penalty+=9;
 }
 for(int i:order)cout<<routes[i].lines;
}





