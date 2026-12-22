using System;
using System.Collections.Generic;

namespace Nexus
{
    /// <summary>How a line is filmed. Auto alternates between the shoulder and close-ups.</summary>
    public enum Framing { Auto, Close, Over, Wide }

    /// <summary>One spoken line, or a question when Ask is set.</summary>
    public sealed class Line
    {
        public string Who, Text, Act;
        public Framing Frame;
        public Func<Campaign, bool> If;
        public Question Ask;
        /// <summary>File name of a future recording: Resources/Voice/&lt;language&gt;/&lt;id&gt;.</summary>
        public string Voice;
    }

    public sealed class Option
    {
        public string Id, Text;
        public Talk Then;
        public Option(string id, string text, Talk then = null)
        {
            Id = id;
            Text = text;
            Then = then;
        }
    }

    /// <summary>Two or three answers. With Seconds above zero the scene goes on without the player and Default counts.</summary>
    public sealed class Question
    {
        public string Id, Label, Default;
        public float Seconds;
        public Option[] Options;
        public Option Get(string id) => Array.Find(Options, o => o.Id == id);
    }

    /// <summary>A conversation written as a chain of calls.</summary>
    public sealed class Talk
    {
        public readonly string Id;
        public readonly List<Line> Lines = new List<Line>();
        public Talk(string id = null) => Id = id;
        Func<Campaign, bool> filter;

        public Talk Say(string who, string text, string act = null, Framing frame = Framing.Auto)
        {
            Lines.Add(new Line { Who = who, Text = text, Act = act, Frame = frame, If = filter });
            return this;
        }
        /// <summary>The lines added inside are only spoken when the condition holds.</summary>
        public Talk When(Func<Campaign, bool> condition, Action<Talk> lines)
        {
            var old = filter;
            filter = old == null ? condition : c => old(c) && condition(c);
            lines(this);
            filter = old;
            return this;
        }
        /// <summary>Label names the decision in summaries; without a label it stays out of them.</summary>
        public Talk Ask(string id, string label, float seconds, string byDefault, params Option[] options)
        {
            Lines.Add(new Line { Who = "Juno", If = filter, Ask = new Question { Id = id, Label = label, Seconds = seconds, Default = byDefault, Options = options } });
            return this;
        }

        /// <summary>Every line including those behind answers.</summary>
        public IEnumerable<Line> Every()
        {
            foreach (var l in Lines)
            {
                yield return l;
                if (l.Ask == null) continue;
                foreach (var o in l.Ask.Options)
                    if (o.Then != null)
                        foreach (var x in o.Then.Every()) yield return x;
            }
        }

        /// <summary>Gives every line its voice file name.</summary>
        public Talk Number(string prefix = null)
        {
            prefix = prefix ?? Id;
            int n = 0;
            foreach (var l in Lines)
            {
                n++;
                l.Voice = prefix+"_"+n.ToString("00");
                if (l.Ask == null) continue;
                foreach (var o in l.Ask.Options) o.Then?.Number(prefix+"_"+o.Id);
            }
            return this;
        }
    }

    /// <summary>Walks through a talk: skips lines whose condition fails and goes into the branch of an answer.</summary>
    public sealed class TalkRunner
    {
        readonly Campaign state;
        readonly Stack<(Talk t, int i)> at = new Stack<(Talk, int)>();
        public TalkRunner(Talk talk, Campaign campaign)
        {
            state = campaign;
            at.Push((talk, 0));
        }

        public Line Next()
        {
            while (at.Count > 0)
            {
                var (t, i) = at.Pop();
                if (i >= t.Lines.Count) continue;
                at.Push((t, i+1));
                var l = t.Lines[i];
                if (l.If == null || l.If(state)) return l;
            }
            return null;
        }

        /// <summary>Stores the answer in the campaign and continues with its branch.</summary>
        public void Answer(Question q, string option)
        {
            var o = q.Get(option) ?? q.Get(q.Default);
            state.Choose(q.Id, option);
            if (o?.Then != null) at.Push((o.Then, 0));
        }
    }

    /// <summary>How long a subtitle has to stay.</summary>
    public static class Reading
    {
        public static float Seconds(string text)
        {
            int n = text?.Length ?? 0;
            return Math.Max(1.7f, Math.Min(8, 1.0f+n*.055f));
        }
    }
}
