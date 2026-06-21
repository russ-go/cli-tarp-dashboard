import unittest

class VisualTestResult(unittest.TextTestResult):
    def startTest(self, test):
        super(unittest.TextTestResult, self).startTest(test)
        if self.showAll:
            self.stream.write(self.getDescription(test))
            self.stream.write(" ... ")
            self.stream.flush()

    def addSuccess(self, test):
        super(unittest.TextTestResult, self).addSuccess(test)
        if self.showAll:
            self.stream.writeln("✅ PASS")
        elif self.dots:
            self.stream.write('.')
            self.stream.flush()

    def addError(self, test, err):
        super(unittest.TextTestResult, self).addError(test, err)
        if self.showAll:
            self.stream.writeln("💥 ERROR")
        elif self.dots:
            self.stream.write('E')
            self.stream.flush()

    def addFailure(self, test, err):
        super(unittest.TextTestResult, self).addFailure(test, err)
        if self.showAll:
            self.stream.writeln("❌ FAIL")
        elif self.dots:
            self.stream.write('F')
            self.stream.flush()

class VisualTestRunner(unittest.TextTestRunner):
    resultclass = VisualTestResult

class TestA(unittest.TestCase):
    def test_foo(self):
        """Test the foo function."""
        pass

if __name__ == '__main__':
    unittest.main(testRunner=VisualTestRunner(verbosity=2))
