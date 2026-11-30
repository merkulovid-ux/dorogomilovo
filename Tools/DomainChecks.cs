using System;
using Dorogomilovo;

static class DomainChecks
{
    static int checks;
    static void Check(bool condition, string label) { checks++; if (!condition) throw new Exception(label); }
    static void Main()
    {
        foreach (int route in new[] {1,2,3})
        {
            var s=new StoryState();
            Check(!s.OpenGate(route),"No gate before quest");
            Check(!s.TakeMedicine(),"No medicine before access");
            Check(!s.DeliverMedicine(),"No reward before item");
            Check(!s.Finish(),"No premature ending");
            Check(s.AcceptQuest(),"Quest begins");
            Check(!s.OpenGate(1),"Persuasion requires notice");
            s.noteRead=true;
            Check(s.OpenGate(route),"Each route opens");
            Check(!s.OpenGate(route),"No repeated payment");
            Check(s.food==(route==2?1:2),"Food charged exactly once");
            Check(s.TakeMedicine(),"Pickup available");
            Check(!s.TakeMedicine(),"No duplicate pickup");
            Check(s.DeliverMedicine(),"Delivery works");
            Check(!s.DeliverMedicine(),"No repeat reward");
            Check(!s.RepairGenerator(),"Requires fuse");
            Check(s.TakeFuse() && !s.TakeFuse(),"Fuse collected once");
            Check(s.RepairGenerator() && !s.RepairGenerator(),"Repair once");
            Check(s.Finish() && !s.Finish(),"Ending reward once");
            Check(s.money==700 && s.experience==200,"Economy consistent");
            Check(s.IsValid(),"Complete state valid");
        }
        Check(!new StoryState {medicineDelivered=true}.IsValid(),"Impossible progression rejected");
        Check(!new StoryState {x=float.NaN}.IsValid(),"NaN rejected");
        Check(!new StoryState {x=999}.IsValid(),"Out-of-world position rejected");
        Check(!new StoryState {version=99}.IsValid(),"Unknown version rejected");
        Console.WriteLine("PASS: "+checks+" domain assertions against actual StoryState.cs; Unity runtime/save tests remain separate.");
    }
}
