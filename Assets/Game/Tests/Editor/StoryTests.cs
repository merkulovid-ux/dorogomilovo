using System;
using System.IO;
using NUnit.Framework;
using UnityEngine;

namespace Dorogomilovo.Tests
{
    public sealed class StoryTests
    {
        string folder;
        string path;
        [SetUp] public void Setup() { folder = Path.Combine(Path.GetTempPath(), "DorogomilovoTest-" + Guid.NewGuid()); Directory.CreateDirectory(folder); path = Path.Combine(folder,"save.json"); }
        [TearDown] public void Cleanup() { if (Directory.Exists(folder)) Directory.Delete(folder, true); }

        [TestCase(1)] [TestCase(2)] [TestCase(3)]
        public void EachRouteCompletesTheEpisodeExactlyOnce(int route)
        {
            var state = new StoryState();
            Assert.IsTrue(state.AcceptQuest()); state.noteRead = true;
            Assert.IsTrue(state.OpenGate(route));
            Assert.AreEqual(route == 2 ? 1 : 2, state.food);
            Assert.IsTrue(state.TakeMedicine()); Assert.IsTrue(state.DeliverMedicine());
            Assert.IsFalse(state.DeliverMedicine());
            Assert.IsTrue(state.TakeFuse()); Assert.IsTrue(state.RepairGenerator());
            Assert.IsFalse(state.RepairGenerator()); Assert.IsTrue(state.Finish()); Assert.IsFalse(state.Finish());
            Assert.AreEqual(700,state.money); Assert.AreEqual(200,state.experience); Assert.IsTrue(state.IsValid());
        }
        [Test] public void QuestCannotBeSkipped()
        {
            var s = new StoryState(); Assert.IsFalse(s.OpenGate(3)); Assert.IsFalse(s.TakeMedicine());
            Assert.IsFalse(s.DeliverMedicine()); Assert.IsFalse(s.RepairGenerator()); Assert.IsFalse(s.Finish());
            s.AcceptQuest(); Assert.IsFalse(s.OpenGate(1)); s.food=0; Assert.IsFalse(s.OpenGate(2));
        }
        [Test] public void PrePickupSaveRestoresTheItemAndQuestTogether()
        {
            var s = new StoryState(); s.AcceptQuest(); s.OpenGate(3); SaveStore.Write(path,s);
            s.TakeMedicine(); Assert.IsTrue(SaveStore.TryRead(path,out s,out _));
            Assert.IsFalse(s.medicineTaken); Assert.IsFalse(s.medicineDelivered); Assert.IsTrue(s.TakeMedicine());
        }
        [Test] public void ReloadDoesNotDuplicateRewards()
        {
            var s = new StoryState(); s.AcceptQuest(); s.OpenGate(3); s.TakeMedicine(); s.DeliverMedicine(); SaveStore.Write(path,s);
            Assert.IsTrue(SaveStore.TryRead(path,out s,out _));
            Assert.IsFalse(s.TakeMedicine()); Assert.IsFalse(s.DeliverMedicine()); Assert.AreEqual(500,s.money);
        }
        [Test] public void CorruptPrimaryUsesValidBackup()
        {
            var s=new StoryState(); SaveStore.Write(path,s); s.AcceptQuest(); SaveStore.Write(path,s);
            File.WriteAllText(path,"{corrupt");
            Assert.IsTrue(SaveStore.TryRead(path,out s,out bool backup)); Assert.IsTrue(backup); Assert.IsFalse(s.questAccepted);
        }
        [Test] public void InvalidStateIsRejectedWithoutInventingProgress()
        {
            File.WriteAllText(path,"{}"); Assert.IsFalse(SaveStore.TryRead(path,out _,out _));
            var s=new StoryState {medicineDelivered=true}; Assert.IsFalse(s.IsValid());
            Assert.Throws<InvalidDataException>(() => SaveStore.Write(path,s));
            s=new StoryState {x=float.NaN}; Assert.IsFalse(s.IsValid());
        }
        [Test] public void SavePreservesGateRouteAndWorldFacts()
        {
            var s=new StoryState(); s.AcceptQuest(); s.noteRead=true; s.OpenGate(1); s.TakeFuse(); s.x=20; s.z=-10;
            SaveStore.Write(path,s); Assert.IsTrue(SaveStore.TryRead(path,out var copy,out _));
            Assert.IsTrue(copy.fuseTaken); Assert.IsTrue(copy.gateOpened); Assert.AreEqual(1,copy.gateRoute);
            Assert.AreEqual(20,copy.x); Assert.AreEqual(-10,copy.z); Assert.IsFalse(copy.medicineTaken);
        }
    }
}
