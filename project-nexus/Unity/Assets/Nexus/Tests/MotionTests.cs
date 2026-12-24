using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using Nexus.Net;

namespace Nexus.Tests
{
    /// <summary>The arithmetic of movement: the same way at every frame rate, and bodies that differ the way they should.</summary>
    public class MotionTests
    {
        static readonly int[] Rates = { 30, 60, 144, 240 };
        static MoveDef M(string id) => BodyPlans.Get(id).Move;

        /// <summary>Runs in a curve, brakes, and returns the end of the way.</summary>
        static (float x, float z, float speed) Course(MoveDef m, int fps)
        {
            float x = 0, z = 0, px = 0, pz = 0, dt = 1f/fps;
            void Part(float seconds, float wx, float wz, bool push)
            {
                for (int i = 0; i < (int)Math.Round(seconds*fps); i++)
                {
                    Locomotion.Run(m, ref x, ref z, wx, wz, push, dt, out float dx, out float dz);
                    px += dx;
                    pz += dz;
                }
            }
            Part(1, 0, m.Sprint, true);
            Part(.5f, m.Sprint, 0, true);
            Part(.5f, 0, -m.Run, true);
            Part(.1f, 0, 0, false);
            return (px, pz, MathF.Sqrt(x*x+z*z));
        }
        [Test] public void AWayIsTheSameAtEveryFrameRate()
        {
            foreach (var p in MoveProfiles.All)
            {
                var a = Course(p.Move, 240);
                float whole = MathF.Sqrt(a.x*a.x+a.z*a.z);
                foreach (int fps in Rates)
                {
                    var b = Course(p.Move, fps);
                    float off = MathF.Sqrt((a.x-b.x)*(a.x-b.x)+(a.z-b.z)*(a.z-b.z));
                    Assert.Less(off, whole*.01f, $"{p.Id} at {fps}: {off:0.000} of {whole:0.0} m");
                }
            }
        }
        [Test] public void AJumpIsTheSameAtEveryFrameRate()
        {
            foreach (var p in MoveProfiles.All)
            {
                var m = p.Move;
                foreach (int fps in Rates)
                {
                    float v = m.Jump, y = 0, top = 0, dt = 1f/fps;
                    for (int i = 0; i < fps*4 && y >= 0; i++)
                    {
                        y += Locomotion.Fall(ref v, m.Gravity*m.Hang, m.Gravity*m.Fall, m.FallMost, dt);
                        top = Math.Max(top, y);
                    }
                    // The highest point can lie between two pictures, the arc itself does not change.
                    Assert.AreEqual(Locomotion.Height(m), top, Locomotion.Height(m)*.012f+m.Gravity*dt*dt*.2f, $"{p.Id} at {fps}");
                }
            }
        }
        [Test] public void FallingStopsAtTheTopSpeed()
        {
            float v = 0, y = 0;
            for (int i = 0; i < 300; i++) y += Locomotion.Fall(ref v, 17, 27, 58, 1/30f);
            Assert.AreEqual(-58, v, .001f);
            Assert.AreEqual(-(58*10-58f*58/(2*27)), y, .5f);
            v = -80;
            Locomotion.Fall(ref v, 17, 27, 58, .01f);
            Assert.AreEqual(-58, v, .001f);
        }
        [Test] public void GlidingIsTheSameHoweverTheTimeIsCut()
        {
            float a = 0, b = 0, wa = Locomotion.Glide(ref a, 50, 2.1f, 1), wb = 0;
            for (int i = 0; i < 144; i++) wb += Locomotion.Glide(ref b, 50, 2.1f, 1/144f);
            Assert.AreEqual(a, b, .01f);
            Assert.AreEqual(wa, wb, .01f);
        }
        [Test] public void SteeringKeepsThePace()
        {
            float x = 0, z = 8;
            Locomotion.Rotate(ref x, ref z, 1, 0, .3f);
            Assert.AreEqual(8, MathF.Sqrt(x*x+z*z), .001f);
            Assert.AreEqual(.3f, MathF.Atan2(x, z), .001f);
            Locomotion.Rotate(ref x, ref z, 1, 0, 9);
            Assert.AreEqual(8, x, .001f);
            x = 0; z = -5;
            Locomotion.Rotate(ref x, ref z, 0, 1, .2f);          // straight behind: some way round, never stuck
            Assert.Greater(MathF.Abs(x), .5f);
        }
        [Test] public void TurningHasALimitAndTakesTheShortWay()
        {
            Assert.AreEqual(-10, Locomotion.Angle(350), .001f);
            Assert.AreEqual(10, Locomotion.Angle(-350), .001f);
            Assert.AreEqual(170+4.2f, Locomotion.Turn(170, -100, 8.5f, 420, .01f), .001f);
            float a = 0, b = 0;
            for (int i = 0; i < 30; i++) a = Locomotion.Turn(a, 90, 13, 900, 1/30f);
            for (int i = 0; i < 144; i++) b = Locomotion.Turn(b, 90, 13, 900, 1/144f);
            Assert.AreEqual(a, b, .5f);
        }

        // ---- the bodies
        [Test] public void EveryBodyCanDoWhatTheWorldAsks()
        {
            foreach (var b in BodyPlans.All)
            {
                var m = b.Move;
                Assert.Greater(Locomotion.Height(m), 1.4f, b.Id);          // a chest-high wall with the pull-up behind it
                Assert.Greater(Locomotion.Leap(m), 6.4f*1.05f, b.Id);      // the widest gap of the Kite Line is 6.4 m, one jump has to do
                Assert.Less(Locomotion.Braking(m, m.Sprint), 4, b.Id);
                Assert.Less(Locomotion.Start(m), 1, b.Id);
            }
        }
        [Test] public void HeroesDoNotMoveAlike()
        {
            MoveDef j = M("juno"), h = M("halcyon"), b = M("basalt");
            Assert.AreEqual((5.2f, 8.6f), (j.Run, j.Sprint));
            Assert.AreEqual((6.6f, 12.5f), (h.Run, h.Sprint));
            Assert.AreEqual((5.6f, 10.4f), (b.Run, b.Sprint));
            Assert.Greater(Locomotion.Start(b), Locomotion.Start(h)*1.4f);
            Assert.Greater(Locomotion.Braking(b, 10), Locomotion.Braking(h, 10)*1.4f);
            Assert.Less(b.TurnMost, h.TurnMost);
            Assert.Less(b.Steer, h.Steer);
            Assert.Greater(h.AirPush, b.AirPush);
            Assert.Greater(h.FlyPush, b.FlyPush);
            Assert.Less(Locomotion.AirTime(b), Locomotion.AirTime(h));
            Assert.Greater(b.Thud, h.Thud);
            Assert.Less(b.DashSpeed, h.DashSpeed);
            Assert.Greater(b.DashSpeed*b.DashTime, h.DashSpeed*h.DashTime*.9f);   // slower, but it gets as far
        }
        [Test] public void FamiliesAreSound()
        {
            var ids = MoveProfiles.All.Select(p => p.Id).ToList();
            Assert.GreaterOrEqual(ids.Count, 16);
            Assert.AreEqual(ids.Count, ids.Distinct().Count());
            foreach (var p in MoveProfiles.All)
            {
                var m = p.Move;
                Assert.Less(m.Crouch, m.Run, p.Id);
                Assert.Less(m.Aim, m.Run, p.Id);
                Assert.Less(m.Run, m.Sprint, p.Id);
                Assert.Greater(Locomotion.Height(m), .9f, p.Id);
                Assert.Less(Locomotion.Height(m), 9, p.Id);
                Assert.Less(Locomotion.Braking(m, m.Sprint), 9, p.Id);
                Assert.Greater(m.DashWait, m.DashTime, p.Id);
                Assert.Greater(p.Camera.Distance, p.Camera.AimDistance, p.Id);
                Assert.Greater(p.Camera.AimDistance, p.Camera.Near*.9f, p.Id);
            }
            // from light to heavy: later off the mark, longer to stop, slower to turn
            string[] order = { "acrobat", "light", "person", "fighter", "knight", "golem", "giant" };
            for (int i = 1; i < order.Length; i++)
            {
                MoveDef a = MoveProfiles.Move(order[i-1]), c = MoveProfiles.Move(order[i]);
                Assert.Less(Locomotion.Braking(a, 7), Locomotion.Braking(c, 7), order[i]);
                Assert.Greater(a.Steer, c.Steer, order[i]);
                Assert.Greater(a.Turn, c.Turn, order[i]);
            }
        }
        /// <summary>Beings from 0.2 m to 60 m use the same camera: a person stays what it was, and the picture shows every size about equally large.</summary>
        [Test] public void TheCameraFitsEverySize()
        {
            CameraDef p = new CameraDef(), one = CameraDef.Sized(1.8f), last = null;
            Assert.AreEqual(p.Distance, one.Distance, 1e-4f);
            Assert.AreEqual(p.Height, one.Height, 1e-4f);
            Assert.AreEqual(p.AimDistance, one.AimDistance, 1e-4f);
            foreach (float tall in new[] { .2f, .5f, 1, 1.8f, 3, 6, 12, 30, 60 })
            {
                var c = CameraDef.Sized(tall);
                double share = Math.Atan(tall*.5/c.Distance)*2*180/Math.PI/68;         // of a picture 68 degrees high
                Assert.Greater(share, .4, $"{tall} m");
                Assert.Less(share, .72, $"{tall} m");
                Assert.Greater(c.Distance, c.AimDistance, $"{tall} m");
                Assert.Less(c.Height, tall, $"{tall} m");
                if (last != null) Assert.Greater(c.Distance, last.Distance, $"{tall} m");
                last = c;
            }
        }
        [Test] public void AProfileIsACopy()
        {
            MoveProfiles.Move("golem").Run = 99;
            Assert.Less(MoveProfiles.Move("golem").Run, 10);
            Assert.AreEqual(MoveProfiles.Move("person").Run, MoveProfiles.Move("nobody").Run);
        }

        // ---- input
        [Test] public void AStickHasADeadMiddleAndAFullEdge()
        {
            float x = .1f, y = .05f;
            Stick.Shape(ref x, ref y, .15f);
            Assert.AreEqual((0f, 0f), (x, y));
            x = .69f; y = .69f;
            Stick.Shape(ref x, ref y, .15f);
            Assert.AreEqual(1, MathF.Sqrt(x*x+y*y), .001f);
            float last = 0;
            for (float t = .16f; t < 1; t += .02f)
            {
                x = 0; y = t;
                Stick.Shape(ref x, ref y, .15f, 1.8f);
                Assert.GreaterOrEqual(y, last);
                Assert.Less(y-last, .06f);                       // no step at the border of the dead zone
                last = y;
            }
        }
        [Test] public void APressWaitsOnceAndNotForEver()
        {
            var p = new Press();
            Assert.IsFalse(p.Take());
            p.Hit(.13f);
            p.Tick(.1f);
            Assert.IsTrue(p.Take());
            Assert.IsFalse(p.Take());
            p.Hit(.13f);
            p.Tick(.14f);
            Assert.IsFalse(p.Take());
        }

        // ---- followers
        [Test] public void AFollowerArrivesWithoutSwinging()
        {
            foreach (int fps in Rates)
            {
                var f = new Follow(0);
                float most = 0, at = 0;
                for (int i = 0; i < fps; i++)
                {
                    f.To(1, .5f, 1f/fps);
                    most = Math.Max(most, f.X);
                    if (i == fps/2-1) at = f.X;
                }
                Assert.LessOrEqual(most, 1.0001f);
                Assert.AreEqual(.9f, at, .02f, fps.ToString());
            }
            var g = new Follow(3);
            g.Most(2);
            Assert.AreEqual(2, g.X);
            g.To(5, 0, .1f);
            Assert.AreEqual(5, g.X);
        }

        // ---- online
        /// <summary>
        /// The mover of the online game on a fixed course: walls, jumps, dash, slide, weapon changes. The number must stay as it is. Whoever moves its
        /// arithmetic into the common core sees here at once whether a single bit has changed.
        /// </summary>
        [Test] public void TheOnlineMoverStillTakesExactlyTheSameWay()
        {
            Assert.AreEqual(Known, Path(), $"path {string.Join(", ", Path().Select(h => "0x"+h.ToString("x8")))}");
            Assert.AreEqual(Path(), Path());
        }
        static readonly uint[] Known = { 0xcfb2ec44, 0xfb35d6e2 };     // written down on 23 December with the mover of version 0.2.4
        static uint[] Path()
        {
            var r = new Random(4711);
            var l = new List<uint>();
            foreach (var rules in Tables.Rules)
            {
                uint h = 2166136261;
                void Add(float f)
                {
                    foreach (byte b in BitConverter.GetBytes(f)) h = (h^b)*16777619;
                }
                var a = Arenas.Get(0);
                var p = Mover.Make(rules, a.Spawns[0].P, 0);
                var c = new Cmd();
                for (int i = 0; i < 3600; i++)
                {
                    if (i%20 == 0)
                    {
                        c.Look((float)(r.NextDouble()*6.28), (float)(r.NextDouble()-.5));
                        c.Move((float)(r.NextDouble()*2-1), (float)(r.NextDouble()*2-1));
                        c.Keys = (Keys)r.Next(0, 256);
                        c.Slot = (byte)r.Next(0, 4);
                    }
                    c.Seq = (uint)i;
                    var o = new Deed();
                    Mover.Step(ref p, c, a, rules, Tables.Kinds[0], ref o);
                    Add(p.Pos.X); Add(p.Pos.Y); Add(p.Pos.Z);
                    Add(p.Vel.X); Add(p.Vel.Y); Add(p.Vel.Z);
                }
                l.Add(h);
            }
            return l.ToArray();
        }

        // ---- camera
        [Test]
        public void EverySituationOfTheCameraIsWithinReason()
        {
            var ids = new System.Collections.Generic.HashSet<string>();
            foreach (var m in CameraModes.All)
            {
                Assert.IsTrue(ids.Add(m.Id), m.Id);
                Assert.That(m.Enter, Is.InRange(.1f, 1.5f), m.Id);
                Assert.That(m.Distance, Is.InRange(.1f, 1.5f), m.Id);
                Assert.That(m.Fov, Is.InRange(-8f, 10f), m.Id);
                Assert.That(Math.Abs(m.Roll), Is.LessThanOrEqualTo(6f), m.Id);
                Assert.That(m.Lag, Is.InRange(0f, .3f), m.Id);
                Assert.That(m.Rise, Is.InRange(.05f, .5f), m.Id);
                Assert.AreSame(m, CameraModes.Of(m.Id));
            }
            Assert.That(ids.Count, Is.GreaterThanOrEqualTo(20));
            Assert.AreSame(CameraModes.Explore, CameraModes.Of("no such thing"));
        }
        [Test]
        public void ALargeBodyIsSeenFromFurtherAway()
        {
            CameraDef small = MoveProfiles.Camera("small"), person = MoveProfiles.Camera("person"), giant = MoveProfiles.Camera("giant");
            Assert.Less(small.Distance, person.Distance);
            Assert.Less(person.Distance, giant.Distance);
            Assert.Less(small.Height, giant.Height);
            Assert.Less(new CameraDef().Distance, CameraDef.Suit().Distance);
            Assert.Less(CameraDef.Suit().Distance, CameraDef.Heavy().Distance);
        }
    }
}
