import sys

with open('D:/my-project/dashboard db compare custom/frontend/src/components/ApiBuilderView.tsx', 'r', encoding='utf-8') as f:
    code = f.read()

# Fix table 1
code = code.replace(
'''          /* TABLE VIEW */
          <div className="bg-bg-panel border border-border-main rounded-2xl shadow-xl overflow-hidden">
            <table className="w-full text-left text-sm">''',
'''          /* TABLE VIEW */
          <div className="bg-bg-panel border border-border-main rounded-2xl shadow-xl overflow-hidden">
            <div className="overflow-x-auto w-full">
              <table className="w-full text-left text-sm whitespace-nowrap min-w-max">'''
)
code = code.replace(
'''              </tbody>
            </table>
          </div>
        )
      )}''',
'''              </tbody>
              </table>
            </div>
          </div>
        )
      )}'''
)

# Fix table 2
code = code.replace(
'''              ) : (
                <div className="border border-border-main rounded-2xl overflow-x-auto shadow-sm">
                  <table className="w-full text-left text-sm">''',
'''              ) : (
                <div className="border border-border-main rounded-2xl overflow-hidden shadow-sm">
                  <div className="overflow-x-auto w-full">
                    <table className="w-full text-left text-sm whitespace-nowrap min-w-max">'''
)
code = code.replace(
'''                    </tbody>
                  </table>
                </div>
              )}''',
'''                    </tbody>
                    </table>
                  </div>
                </div>
              )}'''
)

# Fix table 3
code = code.replace(
'''                  ) : (
                    <div className="border border-border-main rounded-xl overflow-hidden shadow-sm">
                      <table className="w-full text-left border-collapse">''',
'''                  ) : (
                    <div className="border border-border-main rounded-xl overflow-hidden shadow-sm">
                      <div className="overflow-x-auto w-full">
                        <table className="w-full text-left border-collapse whitespace-nowrap min-w-max">'''
)
code = code.replace(
'''                          </tbody>
                        </table>
                    </div>
                  )}''',
'''                          </tbody>
                        </table>
                      </div>
                    </div>
                  )}'''
)

with open('D:/my-project/dashboard db compare custom/frontend/src/components/ApiBuilderView.tsx', 'w', encoding='utf-8') as f:
    f.write(code)

print("Patched!")
