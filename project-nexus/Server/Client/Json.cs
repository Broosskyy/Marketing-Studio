using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace Nexus.Net
{
    /// <summary>Just enough JSON to hand results to test.py.</summary>
    sealed class Json
    {
        readonly StringBuilder b = new StringBuilder("{");

        void Key(string k)
        {
            if (b.Length > 1) b.Append(", ");
            b.Append('"').Append(k).Append("\": ");
        }

        static string Quote(string s) => "\""+(s ?? "").Replace("\\", "\\\\").Replace("\"", "\\\"")+"\"";

        public Json Add(string k, double v)
        {
            Key(k);
            b.Append(v.ToString("0.#####", CultureInfo.InvariantCulture));
            return this;
        }

        public Json Add(string k, bool v)
        {
            Key(k);
            b.Append(v ? "true" : "false");
            return this;
        }

        public Json Add(string k, string v)
        {
            Key(k);
            b.Append(Quote(v));
            return this;
        }

        public Json Add(string k, IEnumerable<string> v)
        {
            Key(k);
            b.Append('[');
            bool first = true;
            foreach (var x in v)
            {
                if (!first) b.Append(", ");
                first = false;
                b.Append(Quote(x));
            }
            b.Append(']');
            return this;
        }

        public override string ToString() => b+"}";
    }
}
