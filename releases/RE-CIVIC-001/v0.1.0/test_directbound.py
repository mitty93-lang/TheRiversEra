import csv,datetime as dt,io,json,subprocess,sys,unittest,zipfile
from pathlib import Path
from directbound import active,audit,day,journey,second

P="ccrta-route95-subset.zip"
DAY="2026-08-24"
ARGS=[P,"0:1406","0:1111",DAY,"--require-trip"]

class Tests(unittest.TestCase):
    def test_actual_feed_and_independent_departures(self):
        out=audit(P,"0:1406","0:1111",day(DAY,True),0,172799)
        expected=["07:45:00","09:25:00","11:05:00","15:45:00","17:25:00","19:05:00","20:45:00","22:20:00"]
        self.assertEqual([x["service_departure"] for x in out["rides"]],expected)
        self.assertTrue(all(x["ride_seconds"]==2700 for x in out["rides"]))
        self.assertEqual(out["agency_timezones"],["America/Chicago"])
        with zipfile.ZipFile(P) as z:
            s=list(csv.DictReader(z.read("stop_times.txt").decode().splitlines()))
            by_trip={}
            for x in s: by_trip.setdefault(x["trip_id"],{})[x["stop_id"]]=x
        actual=sorted(v["0:1406"]["departure_time"] for v in by_trip.values() if len(v)==2 and int(v["0:1406"]["stop_sequence"])<int(v["0:1111"]["stop_sequence"]))
        self.assertEqual(actual,expected)
    def test_require_trip_inactive_day(self):
        r=subprocess.run([sys.executable,"directbound.py",P,"0:1406","0:1111","2026-08-25","--require-trip"],capture_output=True)
        self.assertEqual(r.returncode,1)
        self.assertEqual(json.loads(r.stdout)["rides"],[])
    def test_access_unknown_not_guaranteed(self):
        out=audit(P,"0:1406","0:1111",day(DAY,True),0,172799,True)
        self.assertEqual(out["rides"],[])
        self.assertEqual(out["excluded_trip_counts"],{"wheelchair-unknown":8})
    def test_gtfs_calendar_override(self):
        z=self.fixture()
        self.assertEqual(active(z,dt.date(2026,8,24)),{"X"})
        self.assertEqual(active(z,dt.date(2026,8,25)),set())
    def test_after_midnight_loop_and_frequency(self):
        q=journey(self.fixture(),"A","B",day(DAY,True),second("24:00:00"),second("26:00:00"),True)
        self.assertEqual(q["trip_count"],1)
        self.assertEqual(q["rides"][0]["service_departure"],"25:00:00")
        self.assertEqual(q["rides"][0]["ride_seconds"],1200)
        self.assertEqual(q["excluded_trip_counts"],{"conditional-pickup-or-dropoff":1,"frequency-based-template":1})
    def test_departure_slice(self):
        out=audit(P,"0:1406","0:1111",day(DAY,True),second("15:45:00"),second("17:24:59"))
        self.assertEqual([x["trip_id"] for x in out["rides"]],["13_1262145"])
    def test_cli_exact(self):
        self.assertEqual(subprocess.check_output([sys.executable,"directbound.py",*ARGS]),Path("EXAMPLE-RESULT.json").read_bytes())
    def test_bad_range_and_unknown_stop(self):
        with self.assertRaises(ValueError): audit(P,"0:1406","0:1111",day(DAY,True),100,90)
        with self.assertRaises(ValueError): audit(P,"bad","0:1111",day(DAY,True),0,100)
    def fixture(self):
        b=io.BytesIO()
        with zipfile.ZipFile(b,"w") as z:
            z.writestr("calendar.txt","service_id,monday,tuesday,wednesday,thursday,friday,saturday,sunday,start_date,end_date\nBASE,1,1,0,0,0,0,0,20260801,20260831\n")
            z.writestr("calendar_dates.txt","service_id,date,exception_type\nBASE,20260824,2\nX,20260824,1\nBASE,20260825,2\n")
            z.writestr("stops.txt","stop_id,stop_name,wheelchair_boarding\nA,Origin,1\nB,Destination,1\n")
            z.writestr("trips.txt","trip_id,route_id,service_id,wheelchair_accessible\nT,1,X,1\nF,1,X,1\nC,1,X,1\n")
            z.writestr("frequencies.txt","trip_id\nF\n")
            z.writestr("stop_times.txt","trip_id,stop_id,stop_sequence,arrival_time,departure_time,pickup_type,drop_off_type\nT,B,1,24:50:00,24:50:00,0,0\nT,A,2,25:00:00,25:00:00,0,0\nT,B,3,25:20:00,25:20:00,0,0\nF,A,1,25:00:00,25:00:00,0,0\nF,B,2,25:20:00,25:20:00,0,0\nC,A,1,25:00:00,25:00:00,2,0\nC,B,2,25:20:00,25:20:00,0,0\n")
        z=zipfile.ZipFile(b);self.addCleanup(z.close);return z

if __name__=="__main__": unittest.main()
