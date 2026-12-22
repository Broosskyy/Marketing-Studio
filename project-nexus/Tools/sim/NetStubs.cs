// Stand-in for the one Unity control only the online screens use.
namespace UnityEngine.UI
{
    using UnityEngine.Events;

    /// <summary>A line to type in. Enter() does what a person does: type the text and press the enter key.</summary>
    public class InputField : Selectable
    {
        public enum LineType { SingleLine, MultiLineSubmit, MultiLineNewline }
        public class OnChangeEvent : UnityEvent<string> { }
        public class SubmitEvent : UnityEvent<string> { }
        public class EndEditEvent : UnityEvent<string> { }

        public Text textComponent;
        public Graphic placeholder;
        public int characterLimit;
        public LineType lineType;
        public Color caretColor, selectionColor;
        public bool customCaretColor, isFocused;
        public OnChangeEvent onValueChanged = new();
        public SubmitEvent onSubmit = new();
        public EndEditEvent onEndEdit = new();
        string value = "";

        public string text
        {
            get => value;
            set
            {
                value ??= "";
                if (characterLimit > 0 && value.Length > characterLimit) value = value.Substring(0, characterLimit);
                bool other = value != this.value;
                this.value = value;
                if (textComponent is not null) textComponent.text = value;
                if (placeholder is not null) placeholder.gameObject.SetActive(value == "");
                if (other) onValueChanged.Invoke(value);
            }
        }

        public void Enter(string s)
        {
            text = s;
            onSubmit.Invoke(value);
            onEndEdit.Invoke(value);
        }
    }
}
